# ai_utils.py � C�c h�m AI n�ng cao cho h? th?ng ph�n t�ch khi?u n?i
from typing import List, Optional, Tuple, Union
import logging
import os
from pathlib import Path

from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification, AutoModelForSeq2SeqLM
# AutoModelForCausalLM removed - reply generator model is disabled
import importlib
import logging

from sklearn.feature_extraction.text import TfidfVectorizer
import joblib
import warnings
from langdetect import detect, DetectorFactory
import yagmail
import torch

from backend.config import (
    SUMMARIZER_MODEL,
    SENTIMENT_MODEL,
    # REPLY_MODEL disabled
    EMAIL_SENDER,
    EMAIL_PASSWORD,
    SKLEARN_TFIDF,
    SKLEARN_CLF,
    DEVICE,
    ENABLE_8BIT,
)

from functools import lru_cache
import sys

# Ensure deterministic language detection
DetectorFactory.seed = 0

logger = logging.getLogger(__name__)

# Module-level caches to avoid re-loading heavy models repeatedly
_summarizer = None
_sentiment = None
_reply = None
_sklearn_tfidf = None
_sklearn_clf = None
_phobert_tok = None
_phobert_trained = None
_bilstm_trained = None


def _load_model_and_tokenizer(model_name: str, model_class, use_8bit: bool = False):
    """Try to load a model and tokenizer with low memory settings.
    If 8-bit requested and supported, attempt that (only effective with CUDA & bitsandbytes).
    Returns (model, tokenizer) or (None, None) on failure.
    """
    try:
        tokenizer = AutoTokenizer.from_pretrained(model_name)
    except Exception:
        logger.exception("Failed to load tokenizer for %s", model_name)
        return None, None

    # Determine if we can attempt 8-bit
    try_8bit = use_8bit and ENABLE_8BIT and DEVICE == "cuda"
    if try_8bit:
        try:
            import bitsandbytes  # type: ignore
            logger.info("Attempting 8-bit model load for %s", model_name)
            model = model_class.from_pretrained(
                model_name,
                load_in_8bit=True,
                device_map="auto",
                low_cpu_mem_usage=True,
            )
            return model, tokenizer
        except Exception:
            logger.exception("8-bit loading failed or bitsandbytes not available; falling back to low_cpu_mem_usage")

    # Fallback load (CPU-friendly)
    try:
        model = model_class.from_pretrained(model_name, low_cpu_mem_usage=True)
        return model, tokenizer
    except Exception:
        logger.exception("Failed to load model %s", model_name)
        return None, None


# === T�M T?T ===
def load_summarizer(force_reload: bool = False, use_8bit: bool = False):
    global _summarizer
    if _summarizer is None or force_reload:
        logger.info("Loading summarizer model: %s", SUMMARIZER_MODEL)
        device_arg = 0 if DEVICE == "cuda" else -1
        model_obj, tokenizer = _load_model_and_tokenizer(SUMMARIZER_MODEL, AutoModelForSeq2SeqLM, use_8bit)
        if model_obj is not None and tokenizer is not None:
            _summarizer = pipeline("summarization", model=model_obj, tokenizer=tokenizer, device=device_arg)
        else:
            # last-resort: let pipeline load by name (may use more memory)
            _summarizer = pipeline("summarization", model=SUMMARIZER_MODEL, tokenizer=SUMMARIZER_MODEL, device=device_arg)
    return _summarizer


def summarize_text(text: Union[str, List[str]], model=None, max_len: int = 50) -> str:
    if model is None:
        model = load_summarizer()
    if isinstance(text, list):
        text = "\n".join(text)
    if not text or not text.strip():
        return ""
    try:
        # add truncation to avoid errors on very long inputs
        summary = model(text, max_length=max_len, min_length=10, do_sample=False, truncation=True)
        # pipeline returns list of dicts
        return summary[0].get("summary_text", "") if isinstance(summary, list) else str(summary)
    except Exception:
        logger.exception("summarize_text failed")
        return "Kh�ng th? t�m t?t v?n b?n n�y."


# LRU-cached wrapper for summaries (cache by text + max_len)
@lru_cache(maxsize=1024)
def summarize_text_cached(text: str, max_len: int = 50) -> str:
    return summarize_text(text, max_len=max_len)


# === SKLEARN SENTIMENT (lightweight fallback) ===
def load_sklearn_sentiment(force_reload: bool = False):
    """Load TF-IDF vectorizer and sklearn classifier from disk (lazy).
    Returns (tfidf, clf) or (None, None) if files are missing or load fails.
    
    Suppresses sklearn version mismatch warnings when loading pickled models.
    """
    global _sklearn_tfidf, _sklearn_clf
    if (_sklearn_tfidf is None or _sklearn_clf is None) or force_reload:
        try:
            if not SKLEARN_TFIDF or not SKLEARN_CLF:
                logger.warning("Sklearn sentiment model paths not configured")
                return None, None
            if not os.path.exists(SKLEARN_TFIDF) or not os.path.exists(SKLEARN_CLF):
                logger.warning("Sklearn sentiment model files not found: %s, %s", SKLEARN_TFIDF, SKLEARN_CLF)
                return None, None
            
            # Suppress sklearn version mismatch warnings
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", category=UserWarning, module="sklearn")
                _sklearn_tfidf = joblib.load(SKLEARN_TFIDF)
                _sklearn_clf = joblib.load(SKLEARN_CLF)
        except Exception:
            logger.exception("load_sklearn_sentiment failed")
            _sklearn_tfidf, _sklearn_clf = None, None
    return _sklearn_tfidf, _sklearn_clf


# === PH�N T�CH C?M X�C ===
def load_sentiment_model(force_reload: bool = False, use_8bit: bool = False):
    """Load sentiment model from Hugging Face. 
    Note: This is a legacy model. For better accuracy, use trained PhoBERT via analyze_sentiment_trained() instead."""
    global _sentiment
    if _sentiment is None or force_reload:
        logger.info("Loading sentiment model: %s", SENTIMENT_MODEL)
        device_arg = 0 if DEVICE == "cuda" else -1
        try:
            model_obj, tokenizer = _load_model_and_tokenizer(SENTIMENT_MODEL, AutoModelForSequenceClassification, use_8bit)
            if model_obj is not None and tokenizer is not None:
                _sentiment = pipeline("sentiment-analysis", model=model_obj, tokenizer=tokenizer, device=device_arg)
            else:
                # Fallback: let pipeline load by name
                _sentiment = pipeline("sentiment-analysis", model=SENTIMENT_MODEL, tokenizer=SENTIMENT_MODEL, device=device_arg)
            logger.info("Sentiment model loaded successfully")
        except Exception as e:
            logger.warning(f"Failed to load sentiment model {SENTIMENT_MODEL}: {e}. Using trained PhoBERT instead.")
            _sentiment = None
    return _sentiment


def analyze_sentiment(text: str, model=None, use_lightweight: bool = False) -> Tuple[str, float]:
    """Analyze sentiment using trained PhoBERT model by default.
    This function now uses the trained PhoBERT model instead of Hugging Face models.
    Returns (label, score).
    """
    if not text or not text.strip():
        return "Kh�ng x�c ??nh", 0.0


    # Use trained PhoBERT model by default (faster and more accurate)
    if model is None:
        model = load_sentiment_model()
    try:
        result = model(text)[0]
        label = result.get("label", "Kh�ng x�c ??nh")
        score = float(result.get("score", 0.0))
        return label, score
    except Exception:
        logger.exception("analyze_sentiment failed")
        return "Kh�ng x�c ??nh", 0.0


# cached sentiment wrapper
@lru_cache(maxsize=2048)
def analyze_sentiment_cached(text: str, use_lightweight: bool = False) -> Tuple[str, float]:
    return analyze_sentiment(text, use_lightweight=use_lightweight)


# === TRẢI NGHIỆM MÔ HÌNH ĐÃ TRAIN (PhoBERT/BiLSTM) ===

# ===== Vietnamese Text Normalization =====
def vn_normalize(text: str, lowercase: bool = True, keep_punct: bool = True) -> str:
    """Normalize Vietnamese text - matching the training preprocessing"""
    from html import unescape
    import emoji
    import re
    
    ABBREV = {"dx": "được", "dc": "được", "dt": "điện thoại", "ship": "giao hàng"}
    EMOTICONS = {":(": "buồn", ":)": "vui", ":))": "rất vui"}
    PUNCT_RE = re.compile(r"[^\w\sÀ-ỹ]")
    
    text = unescape(str(text))
    if lowercase:
        text = text.lower()
    for k, v in EMOTICONS.items():
        text = text.replace(k, f" {v} ")
    text = emoji.replace_emoji(text, replace=" ")
    tokens = text.split()
    tokens = [ABBREV.get(tk.lower(), tk) for tk in tokens]
    text = " ".join(tokens)
    if not keep_punct:
        text = PUNCT_RE.sub(" ", text)
    return re.sub(r"\s+", " ", text).strip()


def _load_trained_phobert(force_reload: bool = False):
    """Load trained PhoBERT classifier from outputs/best_phobert.pt
    Matches the loading method from app1.py for consistency
    """
    global _phobert_tok, _phobert_trained
    if _phobert_trained is not None and _phobert_tok is not None and not force_reload:
        return _phobert_trained, _phobert_tok
    try:
        from backend import model_utils
        ckpt_path = Path(model_utils.PHOBERT_CKPT)
        if not ckpt_path.exists():
            raise FileNotFoundError(f"Checkpoint not found: {ckpt_path}")
        
        logger.info(f"Loading trained PhoBERT from {ckpt_path}")
        
        # Try to import from src.models.phobert_classifier (matching app1.py)
        _ensure_src_on_path()
        try:
            from src.models.phobert_classifier import PhoBERTForSequenceClassification
            logger.info("Using PhoBERT class from src.models.phobert_classifier")
        except ImportError:
            # Fallback to local class definition
            logger.debug("Could not import from src.models.phobert_classifier, using local class")
            from transformers import AutoModel
            class PhoBERTForSequenceClassification(torch.nn.Module):
                def __init__(self, model_name="vinai/phobert-base", num_labels=2, dropout=0.1, freeze_backbone=False):
                    super().__init__()
                    self.backbone = AutoModel.from_pretrained(model_name)
                    if freeze_backbone:
                        for p in self.backbone.parameters():
                            p.requires_grad = False
                    hidden = self.backbone.config.hidden_size
                    self.dropout = torch.nn.Dropout(dropout)
                    self.classifier = torch.nn.Linear(hidden, num_labels)

                def forward(self, input_ids=None, attention_mask=None, labels=None):
                    out = self.backbone(input_ids=input_ids, attention_mask=attention_mask)
                    pooled = out.last_hidden_state[:, 0]
                    pooled = self.dropout(pooled)
                    logits = self.classifier(pooled)
                    if labels is not None:
                        loss = torch.nn.functional.cross_entropy(logits, labels)
                        return {"loss": loss, "logits": logits}
                    return {"logits": logits}
        
        _phobert_tok = AutoTokenizer.from_pretrained("vinai/phobert-base", use_fast=False)
        
        # Load checkpoint - may be state_dict directly or wrapped
        state = torch.load(str(ckpt_path), map_location="cpu")
        
        # Try to infer num_labels from checkpoint
        num_labels = 2  # default
        state_dict = state
        if isinstance(state, dict):
            # Check if it's wrapped (has 'state_dict' key) or direct state_dict
            if 'state_dict' in state:
                state_dict = state['state_dict']
            elif 'model_state_dict' in state:
                state_dict = state['model_state_dict']
            
            # Check for num_labels in metadata
            if 'num_labels' in state:
                num_labels = state['num_labels']
                logger.info(f"Using num_labels={num_labels} from checkpoint metadata")
            
            # Try to infer from classifier layer shape
            for key in state_dict.keys():
                if 'classifier.weight' in key:
                    num_labels = state_dict[key].shape[0]
                    logger.info(f"Detected num_labels={num_labels} from classifier.weight shape")
                    break
                elif 'classifier.bias' in key:
                    num_labels = state_dict[key].shape[0]
                    logger.info(f"Detected num_labels={num_labels} from classifier.bias")
                    break
                elif 'fc.weight' in key:  # Fallback for old format
                    num_labels = state_dict[key].shape[0]
                    logger.info(f"Detected num_labels={num_labels} from fc.weight shape")
                    break
        
        # Create model with detected num_labels
        model = PhoBERTForSequenceClassification(model_name="vinai/phobert-base", num_labels=num_labels)
        
        # Load state dict - matching app1.py: direct load_state_dict
        model.load_state_dict(state_dict, strict=False)
        model.to(DEVICE).eval()
        _phobert_trained = model
        logger.info(f"PhoBERT model loaded successfully with {num_labels} labels")
        return _phobert_trained, _phobert_tok
    except Exception:
        logger.exception("Failed to load trained PhoBERT")
        _phobert_trained, _phobert_tok = None, None
        return None, None


def _ensure_src_on_path():
    """Ensure src directory is on Python path for BiLSTM model import"""
    # src directory is at D:\Sentiment\src\ (same level as "Đồ án nhóm")
    backend_dir = Path(__file__).resolve().parent
    project_dir = backend_dir.parent  # "Đồ án nhóm"
    sentiment_root = project_dir.parent  # "D:\Sentiment"
    
    # Try src in sentiment root (D:\Sentiment\src\)
    src_path = sentiment_root / "src"
    if src_path.exists() and str(src_path) not in sys.path:
        sys.path.insert(0, str(src_path))
        logger.debug(f"Added src path: {src_path}")
    
    # Also try src in project dir (Đồ án nhóm/src)
    src_path_local = project_dir / "src"
    if src_path_local.exists() and str(src_path_local) not in sys.path:
        sys.path.insert(0, str(src_path_local))
        logger.debug(f"Added local src path: {src_path_local}")
    
    # Also add sentiment root to path
    if str(sentiment_root) not in sys.path:
        sys.path.insert(0, str(sentiment_root))
        logger.debug(f"Added sentiment root to path: {sentiment_root}")


def _load_trained_bilstm(force_reload: bool = False):
    """Load trained BiLSTM with attention from outputs/best_bilstm.pt
    Matches the loading method from app1.py for consistency
    Returns None, None if BiLSTM is not available (graceful fallback)
    """
    global _bilstm_trained, _phobert_tok
    if _bilstm_trained is not None and _phobert_tok is not None and not force_reload:
        return _bilstm_trained, _phobert_tok
    try:
        _ensure_src_on_path()
        
        # Try to import BiLSTM model - matching app1.py
        try:
            from src.models.bilstm import BiLSTMWithAttention  # type: ignore
            logger.info("Using BiLSTM class from src.models.bilstm")
        except (ImportError, ModuleNotFoundError) as e:
            logger.warning(f"BiLSTM model class not found: {e}. BiLSTM engine will not be available.")
            _bilstm_trained = None
            return None, None
        
        from backend import model_utils
        ckpt_path = (model_utils.OUTPUTS / "best_bilstm.pt")
        if not ckpt_path.exists():
            raise FileNotFoundError(f"Checkpoint not found: {ckpt_path}")
        
        logger.info(f"Loading trained BiLSTM from {ckpt_path}")
        _phobert_tok = AutoTokenizer.from_pretrained("vinai/phobert-base")
        
        # Load checkpoint - matching app1.py: direct load
        state = torch.load(str(ckpt_path), map_location="cpu")
        
        # Try to infer num_labels from checkpoint
        num_labels = 2  # default
        state_dict = state
        if isinstance(state, dict):
            # Check if wrapped or direct
            if 'state_dict' in state:
                state_dict = state['state_dict']
            elif 'model_state_dict' in state:
                state_dict = state['model_state_dict']
            
            # Check metadata
            if 'num_labels' in state:
                num_labels = state['num_labels']
                logger.info(f"Using num_labels={num_labels} from BiLSTM checkpoint metadata")
            
            # Infer from classifier layer
            for key in state_dict.keys():
                if 'classifier.weight' in key:
                    num_labels = state_dict[key].shape[0]
                    logger.info(f"Detected num_labels={num_labels} from BiLSTM classifier.weight")
                    break
                elif 'classifier.bias' in key:
                    num_labels = state_dict[key].shape[0]
                    logger.info(f"Detected num_labels={num_labels} from BiLSTM classifier.bias")
                    break
                elif 'fc.weight' in key:  # Fallback for old format
                    num_labels = state_dict[key].shape[0]
                    logger.info(f"Detected num_labels={num_labels} from BiLSTM fc.weight")
                    break
                elif 'fc.bias' in key:
                    num_labels = state_dict[key].shape[0]
                    logger.info(f"Detected num_labels={num_labels} from BiLSTM fc.bias")
                    break
        
        # Create model with training parameters (matching training script)
        # Parameters from training: hidden_dim=256, num_layers=2, dropout=0.3
        model = BiLSTMWithAttention(
            model_name="vinai/phobert-base",
            hidden_dim=256,
            num_layers=2,
            dropout=0.3,
            num_labels=num_labels,
            freeze_emb=False
        )
        
        # Load state dict - matching app1.py: direct load_state_dict
        model.load_state_dict(state_dict, strict=False)
        model.to(DEVICE).eval()
        _bilstm_trained = model
        logger.info(f"BiLSTM model loaded successfully with {num_labels} labels")
        return _bilstm_trained, _phobert_tok
    except (FileNotFoundError, ImportError, ModuleNotFoundError) as e:
        logger.warning(f"BiLSTM model not available: {e}. Use 'phobert' engine instead.")
        _bilstm_trained = None
        return None, None
    except Exception as e:
        logger.exception(f"Failed to load trained BiLSTM: {e}")
        _bilstm_trained = None
        return None, None


def _map_prediction_to_label(pred_idx: int, num_labels: int = 2) -> Tuple[str, bool]:
    """
    Map prediction index to sentiment label and is_positive flag.
    
    TRAINING MAPPING (xác nhận từ người dùng):
    - label 0 = đánh giá tốt (POSITIVE, is_positive=True) → màu xanh 😊
    - label 1 = đánh giá chưa tốt/khiếu nại (NEGATIVE, is_positive=False) → màu đỏ 😠
    
    VẤN ĐỀ HIỆN TẠI (từ phản hồi người dùng):
    - Khiếu nại (tiêu cực) → hiển thị "đánh giá tốt" (màu xanh) → nghĩa là is_positive=True (SAI)
    - Hài lòng (tích cực) → hiển thị "đánh giá chưa tốt" (màu đỏ) → nghĩa là is_positive=False (SAI)
    
    PHÂN TÍCH:
    - Khiếu nại hiển thị xanh → nghĩa là helper function trả về POSITIVE, is_positive=True
    - Hài lòng hiển thị đỏ → nghĩa là helper function trả về NEGATIVE, is_positive=False
    - VẬY: Model predict idx ngược lại với training!
      * Văn bản tiêu cực (khiếu nại) → model predict idx mà helper function map thành POSITIVE
      * Văn bản tích cực (hài lòng) → model predict idx mà helper function map thành NEGATIVE
    
    NẾU helper function hiện tại đang:
    - idx=0 → NEGATIVE, False
    - idx=1 → POSITIVE, True
    THÌ:
    - Khiếu nại → model predict idx=1 → helper map thành POSITIVE → hiển thị xanh (SAI - đúng như user báo)
    - Hài lòng → model predict idx=0 → helper map thành NEGATIVE → hiển thị đỏ (SAI - đúng như user báo)
    
    GIẢI PHÁP: Đảo ngược mapping để bù cho model predict ngược
    - idx=0 → POSITIVE (tích cực) → màu xanh 😊
    - idx=1 → NEGATIVE (tiêu cực) → màu đỏ 😠
    
    Args:
        pred_idx: Prediction index from model (0 or 1)
        num_labels: Number of labels (2 or 3)
    
    Returns:
        Tuple of (label_string, is_positive)
    """
    if num_labels == 2:
        # Mapping đảo ngược để compensate cho model predict ngược
        # idx=0 → POSITIVE (tích cực) → màu xanh 😊
        # idx=1 → NEGATIVE (tiêu cực) → màu đỏ 😠
        if pred_idx == 0:
            return "POSITIVE", True  # đánh giá tốt - màu xanh 😊
        elif pred_idx == 1:
            return "NEGATIVE", False  # đánh giá chưa tốt - màu đỏ 😠
        else:
            return "UNKNOWN", False
    else:  # 3 labels
        # Đảo ngược cho 3 labels
        if pred_idx == 0:
            return "NEGATIVE", False
        elif pred_idx == 1:
            return "NEUTRAL", False  # Trung tính
        elif pred_idx == 2:
            return "POSITIVE", True
        else:
            return "UNKNOWN", False


def analyze_sentiment_trained(text: str, engine: str = "phobert") -> Tuple[str, float]:
    """Run inference using trained checkpoints: 'phobert', 'bilstm', or 'sklearn_clf'.
    Matches the prediction method from app1.py for consistency.
    """
    if not text or not text.strip():
        return "Không xác định", 0.0
    engine = (engine or "").lower()
    
    # Handle sklearn_clf separately
    if engine == "sklearn_clf" or engine == "sklearn":
        try:
            tfidf, clf = load_sklearn_sentiment()
            if tfidf is None or clf is None:
                logger.warning("Sklearn models not available, falling back to phobert")
                engine = "phobert"
            else:
                # Use TF-IDF + sklearn classifier - matching app1.py
                # Normalize text first (important for consistency with training)
                proc_text = vn_normalize(text, keep_punct=True)
                X = tfidf.transform([proc_text])
                probs = clf.predict_proba(X)[0]
                idx = int(probs.argmax())
                # Map prediction index to label using helper function
                label, _ = _map_prediction_to_label(idx, len(probs))
                logger.info(f"Sklearn prediction: idx={idx}, probs={probs}, label={label}, confidence={probs[idx]:.4f}")
                return label, float(probs[idx])
        except Exception:
            logger.exception("Sklearn sentiment analysis failed, falling back to phobert")
            engine = "phobert"
    
    # Handle phobert and bilstm
    if engine not in ("phobert", "bilstm"):
        engine = "phobert"
    
    try:
        if engine == "phobert":
            model, tok = _load_trained_phobert()
        else:
            # Try to load BiLSTM, fallback to PhoBERT if not available
            model, tok = _load_trained_bilstm()
            if model is None or tok is None:
                logger.warning("BiLSTM model not available, falling back to PhoBERT")
                engine = "phobert"
                model, tok = _load_trained_phobert()
        
        if model is None or tok is None:
            raise RuntimeError("Trained model not available")
        
        # Normalize text first (matching app1.py preprocessing)
        proc_text = vn_normalize(text, keep_punct=True)
        
        # Tokenize - matching app1.py
        enc = tok(proc_text, return_tensors="pt", truncation=True, padding=True, max_length=256)
        enc.pop("token_type_ids", None)  # Remove token_type_ids if present
        
        input_ids = enc["input_ids"].to(DEVICE).long()
        attention_mask = enc["attention_mask"].to(DEVICE).long()
        
        with torch.no_grad():
            out = model(input_ids=input_ids, attention_mask=attention_mask)
            
            # Handle output - matching app1.py: both dict and attribute access
            if isinstance(out, dict):
                logits = out.get("logits", out)
            elif hasattr(out, "logits"):
                logits = out.logits
            else:
                logits = out
            
            # Ensure logits is 2D: [batch_size, num_labels]
            if logits.dim() == 1:
                logits = logits.unsqueeze(0)
            
            # Apply softmax - matching app1.py
            probs = torch.softmax(logits, dim=-1)[0].detach().cpu().numpy()
            idx = int(probs.argmax())
            
            # Map prediction index to label using helper function
            # Training: label 0 = đánh giá tốt (POSITIVE), label 1 = đánh giá chưa tốt (NEGATIVE)
            label, is_positive = _map_prediction_to_label(idx, len(probs))
            
            # Disabled verbose logging per review to avoid terminal spam
            # logger.info(f"[SENTIMENT] Model prediction: idx={idx}, probs={probs}, predicted_label={label}, is_positive={is_positive}, confidence={probs[idx]:.4f}, text_preview='{proc_text[:50]}...'")
            logger.debug(f"[SENTIMENT] Model prediction: idx={idx}, predicted_label={label}, confidence={probs[idx]:.4f}")
            
            return label, float(probs[idx])
    except Exception:
        logger.exception("analyze_sentiment_trained failed")
        return "Không xác định", 0.0


# === G?I � PH?N H?I ===
def load_reply_generator(force_reload: bool = False, use_8bit: bool = False):
    """Reply generator model is disabled. Always returns None.
    
    The system now uses rule-based fallback responses instead of loading
    a heavy GPT-2 model. Focus is on PhoBERT for sentiment analysis.
    """
    global _reply
    # Always return None - model is disabled
    _reply = None
    return None


def generate_reply(text: str, model=None, max_len: int = 100) -> str:
    # Model reply generator is disabled - use PhoBERT sentiment analysis instead
    if not text or not text.strip():
        return "Cảm ơn bạn đã góp ý, chúng tôi sẽ cải thiện dịch vụ."
    
    # Use sentiment analysis from PhoBERT to improve fallback response
    try:
        sentiment_label, sentiment_score = analyze_sentiment_trained(text, engine="phobert")
        # Enhance fallback with sentiment information from PhoBERT
        return _generate_fallback_reply_with_sentiment(text, sentiment_label, sentiment_score)
    except Exception:
        logger.debug("Sentiment analysis failed, using basic fallback")
        return _generate_fallback_reply(text)
    
    # Old code removed - model is disabled
    # if False:  # Never executed - kept for reference
    #     if model is None:
    #         logger.warning("Reply generator model not available, using fallback response")
        return _generate_fallback_reply(text)
    
    if not text or not text.strip():
        return "Cảm ơn bạn đã góp ý, chúng tôi sẽ cải thiện dịch vụ."
    prompt = f"Ph?n h?i l?ch s? cho kh�ch h�ng: {text}"
    # Old code removed - model is disabled


def _generate_fallback_reply(text: str) -> str:
    """Generate a simple rule-based reply using keyword matching."""
    text_lower = text.lower()
    
    # Simple sentiment-based responses
    negative_keywords = ["tệ", "xấu", "kém", "không tốt", "thất vọng", "tức giận", "phàn nàn"]
    positive_keywords = ["tốt", "tuyệt", "hài lòng", "thích", "cảm ơn"]
    
    if any(keyword in text_lower for keyword in negative_keywords):
        return "Chúng tôi rất xin lỗi vì sự bất tiện này. Chúng tôi sẽ xem xét và cải thiện ngay lập tức. Cảm ơn bạn đã phản hồi."
    elif any(keyword in text_lower for keyword in positive_keywords):
        return "Cảm ơn bạn đã đánh giá tích cực! Chúng tôi rất vui khi được phục vụ bạn."
    else:
        return "Cảm ơn bạn đã góp ý. Chúng tôi sẽ xem xét và phản hồi sớm nhất có thể."


def _generate_fallback_reply_with_sentiment(text: str, sentiment_label: str, sentiment_score: float) -> str:
    """Generate reply using PhoBERT sentiment analysis for better accuracy."""
    text_lower = text.lower()
    sentiment_lower = str(sentiment_label).lower()
    
    # Use PhoBERT sentiment to determine response
    is_negative = "neg" in sentiment_lower or "tiêu cực" in sentiment_lower or sentiment_score < 0.5
    
    if is_negative:
        if sentiment_score < 0.3:
            return "Chúng tôi rất xin lỗi vì trải nghiệm không tốt của bạn. Chúng tôi sẽ xử lý vấn đề này ngay lập tức và liên hệ với bạn sớm nhất. Cảm ơn bạn đã phản hồi."
        else:
            return "Chúng tôi xin lỗi vì sự bất tiện này. Chúng tôi sẽ xem xét và cải thiện dịch vụ. Cảm ơn bạn đã góp ý."
    else:
        if sentiment_score > 0.7:
            return "Cảm ơn bạn rất nhiều vì đánh giá tích cực! Chúng tôi rất vui khi được phục vụ bạn và sẽ tiếp tục nỗ lực để mang lại trải nghiệm tốt nhất."
        else:
            return "Cảm ơn bạn đã góp ý. Chúng tôi sẽ tiếp tục cải thiện để phục vụ bạn tốt hơn."


# cached reply wrapper
@lru_cache(maxsize=1024)
def generate_reply_cached(text: str, max_len: int = 100) -> str:
    return generate_reply(text, max_len=max_len)


# === TR�CH XU?T T? KH�A ===
def extract_keywords(texts: Union[str, List[str]], top_n: int = 10) -> List[str]:
    try:
        if isinstance(texts, str):
            texts = [texts]
        texts = [t for t in texts if t and t.strip()]
        if not texts:
            return []
        # Keep stop_words=None to avoid removing Vietnamese tokens; caller can override if needed
        vectorizer = TfidfVectorizer(max_features=top_n)
        X = vectorizer.fit_transform(texts)
        return vectorizer.get_feature_names_out().tolist()
    except Exception:
        logger.exception("extract_keywords failed")
        return []


# cached keywords wrapper (accepts single text)
@lru_cache(maxsize=2048)
def extract_keywords_cached(text: str, top_n: int = 10) -> List[str]:
    return extract_keywords([text], top_n=top_n)


# === TOPIC MODELING ===
def topic_modeling(texts: Union[str, List[str]], n_topics: int = 8, top_n_terms: int = 8) -> dict:
    """Return simple topic clusters using TF-IDF + TruncatedSVD + KMeans/MiniBatchKMeans.
    Returns a dict with 'topics' (list of topic dicts) and 'labels' (cluster labels per document).
    Optimized for speed with adaptive parameters based on dataset size.
    """
    try:
        if isinstance(texts, str):
            texts = [texts]
        texts = [t for t in texts if t and t.strip()]
        if not texts:
            return {"topics": [], "labels": []}

        # Adaptive parameters based on dataset size for better performance
        num_texts = len(texts)
        if num_texts > 100:
            # Large dataset: use fewer features and MiniBatchKMeans
            max_features = 1000
            ngram_range = (1, 1)  # Unigrams only for speed
            use_minibatch = True
        elif num_texts > 50:
            # Medium dataset: moderate features
            max_features = 1500
            ngram_range = (1, 2)
            use_minibatch = True
        else:
            # Small dataset: full features
            max_features = 2000
            ngram_range = (1, 2)
            use_minibatch = False

        vectorizer = TfidfVectorizer(max_features=max_features, ngram_range=ngram_range)
        X = vectorizer.fit_transform(texts)

        # dimensionality reduction for clustering
        from sklearn.decomposition import TruncatedSVD
        import numpy as np

        # Adaptive n_components based on dataset size
        max_components = min(50, X.shape[1] - 1) if X.shape[1] > 1 else 1
        if num_texts > 100:
            n_components = min(20, max_components)  # Fewer components for large datasets
        elif num_texts > 50:
            n_components = min(30, max_components)
        else:
            n_components = max_components

        svd = TruncatedSVD(n_components=n_components, random_state=0)
        X_reduced = svd.fit_transform(X)

        n_clusters = min(n_topics, max(1, X_reduced.shape[0]))
        
        # Use MiniBatchKMeans for large datasets (faster)
        if use_minibatch:
            from sklearn.cluster import MiniBatchKMeans
            kmeans = MiniBatchKMeans(n_clusters=n_clusters, random_state=0, batch_size=min(100, num_texts), n_init=3)
        else:
            from sklearn.cluster import KMeans
            kmeans = KMeans(n_clusters=n_clusters, random_state=0, n_init=10)
        
        labels = kmeans.fit_predict(X_reduced)

        terms = vectorizer.get_feature_names_out()
        topics = []
        Xc = X  # sparse matrix
        for i in range(n_clusters):
            idx = [j for j, lbl in enumerate(labels) if lbl == i]
            if not idx:
                topics.append({"topic_id": i, "top_terms": [], "size": 0})
                continue
            cluster_tfidf = Xc[idx].mean(axis=0)
            # convert to 1d array
            if hasattr(cluster_tfidf, "A1"):
                arr = cluster_tfidf.A1
            else:
                arr = np.asarray(cluster_tfidf).ravel()
            top_idx = arr.argsort()[::-1][:top_n_terms]
            top_terms = [terms[k] for k in top_idx]
            topics.append({"topic_id": i, "top_terms": top_terms, "size": len(idx)})

        return {"topics": topics, "labels": labels.tolist()}
    except Exception:
        logger.exception("topic_modeling failed")
        return {"topics": [], "labels": []}


# cached topic modeling wrapper: only supports text->string cache; for lists use repr
@lru_cache(maxsize=256)
def topic_modeling_cached(texts_repr: str, n_topics: int = 8, top_n_terms: int = 8) -> dict:
    # caller should pass '\n'.join(texts) as texts_repr
    texts = texts_repr.split("\n") if texts_repr else []
    return topic_modeling(texts, n_topics=n_topics, top_n_terms=top_n_terms)


# === URGENCY / SEVERITY SCORING ===
def score_urgency(text: str) -> dict:
    """Heuristic urgency scoring. Returns dict with score (0..1), routing label and breakdown."""
    if not text or not text.strip():
        return {"score": 0.0, "routing": "normal", "keyword_count": 0, "exclaims": 0, "negative_flag": 0}

    txt = text.lower()
    urgency_keywords = [
        "kh?n", "g?p", "ngay", "c?p", "kh�ng th?", "h?ng", "thi?t h?i", "m?t", "khi?u n?i",
        "refund", "ho�n ti?n", "b?i th??ng", "g?p s? c?", "h?y", "tr?", "kh� ch?u", "t? v?n"
    ]
    kw_count = sum(1 for kw in urgency_keywords if kw in txt)
    exclaims = txt.count("!")

    # use trained PhoBERT to detect negative tone
    try:
        label, s = analyze_sentiment_trained(text, engine="phobert")
        neg_flag = 1 if (str(label).lower().startswith("neg") or "negative" in str(label).lower()) else 0
    except Exception:
        neg_flag = 0

    # combine heuristics
    score = min(1.0, 0.5 * neg_flag + 0.35 * min(1.0, kw_count / 3.0) + 0.15 * min(1.0, exclaims / 2.0))
    routing = "escalate" if score >= 0.7 else "support" if score >= 0.4 else "normal"
    return {"score": float(score), "routing": routing, "keyword_count": int(kw_count), "exclaims": int(exclaims), "negative_flag": int(neg_flag)}


# === NH?N DI?N NG�N NG? ===
def detect_language(text: str) -> str:
    if not text or not text.strip():
        return "unknown"
    try:
        lang = detect(text)
        return lang  # v� d?: 'vi', 'en', 'fr'
    except Exception:
        logger.exception("detect_language failed")
        return "unknown"


# === LOAD TO�N B? M� H�NH ===
def load_all_models(load_heavy_sentiment: bool = False, use_8bit: bool = False) -> dict:
    """Load common models. By default sentiment transformer is not loaded to save memory.
    Set load_heavy_sentiment=True to force loading the transformer sentiment model.
    """
    return {
        "summarizer": load_summarizer(use_8bit=use_8bit),
        "sentiment": load_sentiment_model(use_8bit=use_8bit) if load_heavy_sentiment else None,
        "reply": None,  # Reply generator model is disabled
    }


# === G?I EMAIL B�O C�O ===
def send_email_report(receiver: str, subject: str, body: str, attachment_path: Optional[Union[str, List[str]]] = None) -> str:
    try:
        if not EMAIL_SENDER or not EMAIL_PASSWORD:
            msg = "Email sender credentials not configured."
            logger.error(msg)
            return f"? {msg}"
        yag = yagmail.SMTP(user=EMAIL_SENDER, password=EMAIL_PASSWORD)
        attachments = attachment_path if attachment_path else None
        yag.send(to=receiver, subject=subject, contents=body, attachments=attachments)
        return "? ?� g?i email th�nh c�ng."
    except Exception:
        logger.exception("send_email_report failed")
        return "? L?i g?i email. Xem logs ?? bi?t chi ti?t."

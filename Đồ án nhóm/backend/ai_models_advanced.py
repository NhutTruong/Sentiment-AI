# ai_models_advanced.py - Advanced AI models for Sentiview AI
"""
Advanced AI models:
- KeyBERT for keyword extraction
- BERTopic for topic modeling
- BARTpho/T5 for summarization
- HateSpeech detection
- Sarcasm detection
"""

import logging
from typing import List, Dict, Any, Optional, Tuple
import numpy as np

logger = logging.getLogger(__name__)

# Try to import optional dependencies
try:
    from keybert import KeyBERT
    _HAS_KEYBERT = True
except ImportError:
    _HAS_KEYBERT = False
    logger.warning("KeyBERT not installed. Install with: pip install keybert")

try:
    from bertopic import BERTopic
    _HAS_BERTOPIC = True
except ImportError:
    _HAS_BERTOPIC = False
    logger.warning("BERTopic not installed. Install with: pip install bertopic")

try:
    from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
    _HAS_TRANSFORMERS = True
except ImportError:
    _HAS_TRANSFORMERS = False
    logger.warning("transformers not installed")


# Global model caches
_keybert_model = None
_bertopic_model = None
_hatespeech_model = None
_sarcasm_model = None


# === KEYBERT for Keyword Extraction ===

def load_keybert(model_name: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"):
    """Load KeyBERT model for keyword extraction"""
    global _keybert_model
    if _keybert_model is None and _HAS_KEYBERT:
        try:
            logger.info(f"Loading KeyBERT with model: {model_name}")
            _keybert_model = KeyBERT(model_name)
        except Exception as e:
            logger.error(f"Failed to load KeyBERT: {e}")
            _keybert_model = None
    return _keybert_model


def extract_keywords_keybert(
    texts: List[str],
    top_n: int = 10,
    keyphrase_ngram_range: Tuple[int, int] = (1, 2),
    use_mmr: bool = True,
    diversity: float = 0.5
) -> List[str]:
    """Extract keywords using KeyBERT"""
    if not texts or not any(texts):
        return []
    
    model = load_keybert()
    if model is None:
        logger.warning("KeyBERT not available, falling back to TF-IDF")
        from backend.ai_utils import extract_keywords
        return extract_keywords(texts, top_n=top_n)
    
    try:
        # Combine texts if multiple
        combined_text = " ".join(texts) if isinstance(texts, list) else texts
        keywords = model.extract_keywords(
            combined_text,
            keyphrase_ngram_range=keyphrase_ngram_range,
            top_n=top_n,
            use_mmr=use_mmr,
            diversity=diversity
        )
        # Extract just the keywords (first element of each tuple)
        return [kw[0] for kw in keywords]
    except Exception as e:
        logger.exception("KeyBERT extraction failed")
        return []


# === BERTopic for Topic Modeling ===

def load_bertopic(
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
    language: str = "vietnamese"
):
    """Load BERTopic model"""
    global _bertopic_model
    if _bertopic_model is None and _HAS_BERTOPIC:
        try:
            logger.info(f"Loading BERTopic with embedding: {embedding_model}")
            _bertopic_model = BERTopic(
                embedding_model=embedding_model,
                language=language,
                calculate_probabilities=True,
                verbose=True
            )
        except Exception as e:
            logger.error(f"Failed to load BERTopic: {e}")
            _bertopic_model = None
    return _bertopic_model


def topic_modeling_bertopic(
    texts: List[str],
    n_topics: Optional[int] = None,
    top_n_words: int = 10
) -> Dict[str, Any]:
    """Topic modeling using BERTopic"""
    if not texts or not any(texts):
        return {"topics": [], "labels": []}
    
    model = load_bertopic()
    if model is None:
        logger.warning("BERTopic not available, falling back to TF-IDF + KMeans")
        from backend.ai_utils import topic_modeling
        return topic_modeling(texts, n_topics=n_topics or 8, top_n_terms=top_n_words)
    
    try:
        # Fit model
        topics, probs = model.fit_transform(texts)
        
        # Get topic info
        topic_info = model.get_topic_info()
        
        # Format results
        result_topics = []
        for topic_id in topic_info["Topic"].values:
            if topic_id == -1:  # Outlier topic
                continue
            words = model.get_topic(topic_id)
            if words:
                top_words = [word[0] for word in words[:top_n_words]]
                # Count documents in this topic
                count = int((topics == topic_id).sum())
                result_topics.append({
                    "topic_id": int(topic_id),
                    "top_terms": top_words,
                    "size": count
                })
        
        return {
            "topics": result_topics,
            "labels": topics.tolist() if hasattr(topics, 'tolist') else list(topics)
        }
    except Exception as e:
        logger.exception("BERTopic modeling failed")
        return {"topics": [], "labels": []}


# === BARTpho/T5 for Summarization ===

def load_summarizer_bartpho(model_name: str = "vinai/bartpho-syllable"):
    """Load BARTpho model for Vietnamese summarization"""
    if not _HAS_TRANSFORMERS:
        return None
    
    try:
        from transformers import pipeline as hf_pipeline
        from backend.config import DEVICE
        device = 0 if DEVICE == "cuda" else -1
        logger.info(f"Loading BARTpho summarizer: {model_name}")
        return hf_pipeline("summarization", model=model_name, device=device)
    except Exception as e:
        logger.error(f"Failed to load BARTpho: {e}")
        return None


def summarize_bartpho(text: str, max_length: int = 100, min_length: int = 30) -> str:
    """Summarize using BARTpho"""
    model = load_summarizer_bartpho()
    if model is None:
        # Fallback to existing summarizer
        from backend.ai_utils import summarize_text
        return summarize_text(text, max_len=max_length)
    
    try:
        result = model(text, max_length=max_length, min_length=min_length, do_sample=False)
        if isinstance(result, list) and result:
            return result[0].get("summary_text", "")
        return str(result)
    except Exception as e:
        logger.exception("BARTpho summarization failed")
        from backend.ai_utils import summarize_text
        return summarize_text(text, max_len=max_length)


# === HateSpeech Detection ===

def load_hatespeech_model(model_name: str = "vinai/phobert-base-v2"):
    """Load hate speech detection model"""
    global _hatespeech_model
    if _hatespeech_model is None and _HAS_TRANSFORMERS:
        try:
            from backend.config import DEVICE
            device = 0 if DEVICE == "cuda" else -1
            logger.info(f"Loading hate speech model: {model_name}")
            # Note: This is a placeholder - you need to fine-tune or use a pre-trained hate speech model
            # For now, we'll use sentiment analysis as a proxy
            _hatespeech_model = pipeline(
                "sentiment-analysis",
                model=model_name,
                device=device
            )
        except Exception as e:
            logger.error(f"Failed to load hate speech model: {e}")
            _hatespeech_model = None
    return _hatespeech_model


def detect_hatespeech(text: str) -> Dict[str, Any]:
    """Detect hate speech in text"""
    if not text or not text.strip():
        return {"is_hatespeech": False, "confidence": 0.0, "label": "clean"}
    
    # Heuristic-based detection (replace with trained model)
    hate_keywords = [
        "đồ ngu", "đồ dốt", "đồ khùng", "đồ điên", "chết tiệt",
        "đồ chó", "đồ súc vật", "thằng ngu", "con ngu"
    ]
    
    text_lower = text.lower()
    keyword_count = sum(1 for kw in hate_keywords if kw in text_lower)
    
    # Use sentiment as additional signal (using trained PhoBERT)
    try:
        from backend.ai_utils import analyze_sentiment_trained
        sentiment_label, sentiment_score = analyze_sentiment_trained(text, engine="phobert")
        is_negative = "neg" in str(sentiment_label).lower() or "negative" in str(sentiment_label).lower()
    except Exception:
        is_negative = False
    
    # Combine heuristics
    is_hatespeech = keyword_count > 0 or (is_negative and keyword_count > 0)
    confidence = min(1.0, 0.3 * keyword_count + (0.7 if is_negative else 0.0))
    
    return {
        "is_hatespeech": bool(is_hatespeech),
        "confidence": float(confidence),
        "label": "hatespeech" if is_hatespeech else "clean",
        "keyword_matches": keyword_count
    }


# === Sarcasm Detection ===

def load_sarcasm_model():
    """Load sarcasm detection model"""
    global _sarcasm_model
    if _sarcasm_model is None:
        # Placeholder - implement with trained model
        _sarcasm_model = "placeholder"
    return _sarcasm_model


def detect_sarcasm(text: str) -> Dict[str, Any]:
    """Detect sarcasm in text"""
    if not text or not text.strip():
        return {"is_sarcastic": False, "confidence": 0.0}
    
    # Heuristic-based detection (replace with trained model)
    sarcasm_indicators = [
        "ha ha", "haha", "lol", "vui quá", "tuyệt vời quá",
        "tốt quá", "hay quá", "giỏi quá", "👍", "👏"
    ]
    
    # Check for excessive punctuation (common in sarcasm)
    exclamation_count = text.count("!") + text.count("?")
    has_excessive_punct = exclamation_count > 2
    
    # Check for sarcasm indicators
    text_lower = text.lower()
    has_indicators = any(indicator in text_lower for indicator in sarcasm_indicators)
    
    # Use sentiment mismatch (positive words but negative context)
    try:
        from backend.ai_utils import analyze_sentiment_trained
        sentiment_label, sentiment_score = analyze_sentiment_trained(text, engine="phobert")
        is_positive_words = any(word in text_lower for word in ["tốt", "hay", "tuyệt", "giỏi", "xuất sắc"])
        is_negative_sentiment = "neg" in str(sentiment_label).lower()
        sentiment_mismatch = is_positive_words and is_negative_sentiment
    except Exception:
        sentiment_mismatch = False
    
    is_sarcastic = has_indicators or (has_excessive_punct and sentiment_mismatch)
    confidence = 0.3 if has_indicators else (0.5 if sentiment_mismatch else 0.1)
    
    return {
        "is_sarcastic": bool(is_sarcastic),
        "confidence": float(confidence),
        "indicators": {
            "has_sarcasm_words": has_indicators,
            "excessive_punctuation": has_excessive_punct,
            "sentiment_mismatch": sentiment_mismatch
        }
    }


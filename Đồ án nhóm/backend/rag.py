import os
import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional

import numpy as np

logger = logging.getLogger(__name__)

# Optional FAISS support
try:
    import faiss
    _HAS_FAISS = True
except Exception:
    _HAS_FAISS = False

# Sentence-transformers for embeddings
try:
    from sentence_transformers import SentenceTransformer
    _HAS_SENTENCE = True
except Exception:
    _HAS_SENTENCE = False


class EmbeddingModel:
    def __init__(self, model_name: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"):
        if not _HAS_SENTENCE:
            raise RuntimeError("sentence-transformers is not installed")
        self.model_name = model_name
        self.model: Optional[SentenceTransformer] = None

    def load(self):
        if self.model is None:
            logger.info("Loading embedding model: %s", self.model_name)
            self.model = SentenceTransformer(self.model_name)
        return self.model

    def encode(self, texts: List[str], batch_size: int = 32, normalize: bool = True) -> np.ndarray:
        m = self.load()
        embs = m.encode(texts, batch_size=batch_size, show_progress_bar=False, convert_to_numpy=True)
        embs = embs.astype("float32")
        if normalize:
            norms = np.linalg.norm(embs, axis=1, keepdims=True)
            norms[norms == 0] = 1.0
            embs = embs / norms
        return embs


class RAGIndex:
    def __init__(self, index_dir: str = None, emb_model_name: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"):
        # Use project root AI_models/indexes if index_dir not specified
        if index_dir is None:
            base_dir = Path(__file__).resolve().parent.parent
            index_dir = str(base_dir / "AI_models" / "indexes")
        
        self.index_dir = Path(index_dir)
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.emb = EmbeddingModel(emb_model_name)
        self._index = None
        self._ids: List[str] = []
        self._docs: Dict[str, str] = {}
        self._matrix: Optional[np.ndarray] = None
        self._dim: Optional[int] = None
        self._name = "default"
        self.use_faiss = _HAS_FAISS

    def _meta_path(self, name: str):
        return self.index_dir / f"{name}_meta.json"

    def _faiss_path(self, name: str):
        return self.index_dir / f"{name}.index"

    def _npy_path(self, name: str):
        return self.index_dir / f"{name}_embs.npy"

    def build(self, texts: List[str], ids: Optional[List[str]] = None, name: str = "default", overwrite: bool = True):
        if ids is None:
            ids = [str(i) for i in range(len(texts))]
        if len(ids) != len(texts):
            raise ValueError("ids and texts must have same length")

        logger.info("Building RAG index '%s' for %d documents", name, len(texts))
        embs = self.emb.encode(texts)
        self._dim = embs.shape[1]
        self._ids = ids
        self._docs = dict(zip(ids, texts))
        self._name = name

        if self.use_faiss:
            idx = faiss.IndexFlatIP(self._dim)
            # FAISS expects contiguous float32
            idx.add(np.ascontiguousarray(embs))
            self._index = idx
            # save
            faiss.write_index(self._index, str(self._faiss_path(name)))
        else:
            # keep matrix in memory and save as numpy file
            self._matrix = np.ascontiguousarray(embs)
            np.save(str(self._npy_path(name)), self._matrix)

        meta = {"ids": self._ids, "dim": int(self._dim), "name": name}
        with open(self._meta_path(name), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False)

        logger.info("Index built and saved: %s", name)
        return {"name": name, "size": len(texts)}

    def load(self, name: str = "default") -> Dict[str, Any]:
        meta_file = self._meta_path(name)
        if not meta_file.exists():
            raise FileNotFoundError(f"Index meta not found: {meta_file}")
        meta = json.load(open(meta_file, encoding="utf-8"))
        self._ids = meta.get("ids", [])
        self._dim = int(meta.get("dim")) if meta.get("dim") else None
        self._name = name
        if self.use_faiss and self._faiss_path(name).exists():
            self._index = faiss.read_index(str(self._faiss_path(name)))
        elif self._npy_path(name).exists():
            self._matrix = np.load(str(self._npy_path(name)))
        else:
            logger.warning("No index file found for %s (faiss=%s)", name, self.use_faiss)
        # Try to load docs if available in a docs file
        docs_file = self.index_dir / f"{name}_docs.json"
        if docs_file.exists():
            self._docs = json.load(open(docs_file, encoding="utf-8"))
        return {"name": name, "size": len(self._ids)}

    def save_docs(self, name: str = "default"):
        docs_file = self.index_dir / f"{name}_docs.json"
        with open(docs_file, "w", encoding="utf-8") as f:
            json.dump(self._docs, f, ensure_ascii=False)

    def search(self, query: str, top_k: int = 5, name: str = "default") -> List[Dict[str, Any]]:
        if not query or not query.strip():
            return []
        q_emb = self.emb.encode([query])[0]
        if self.use_faiss and self._index is not None:
            D, I = self._index.search(np.ascontiguousarray(np.array([q_emb])), top_k)
            results = []
            for score, idx in zip(D[0], I[0]):
                if idx < 0 or idx >= len(self._ids):
                    continue
                doc_id = self._ids[idx]
                results.append({"id": doc_id, "text": self._docs.get(doc_id), "score": float(score)})
            return results
        elif self._matrix is not None:
            mat = self._matrix
            # ensure normalized
            qn = q_emb / (np.linalg.norm(q_emb) + 1e-9)
            mats_norm = mat / (np.linalg.norm(mat, axis=1, keepdims=True) + 1e-9)
            sims = np.dot(mats_norm, qn)
            idxs = np.argsort(-sims)[:top_k]
            results = []
            for idx in idxs:
                results.append({"id": self._ids[int(idx)], "text": self._docs.get(self._ids[int(idx)]), "score": float(sims[int(idx)])})
            return results
        else:
            raise RuntimeError("Index not built or loaded")

    def index_exists(self, name: str = "default") -> bool:
        return self._meta_path(name).exists()


# global singleton
_default_index = RAGIndex()


def index_exists(name: str = "default") -> bool:
    """Check if RAG index exists"""
    return _default_index.index_exists(name)

# Pre-load embedding model to avoid loading delay on first request
def _preload_embedding_model():
    """Pre-load embedding model on startup to avoid delay on first request"""
    try:
        logger.info("Pre-loading embedding model for RAG...")
        _default_index.emb.load()
        logger.info("Embedding model pre-loaded successfully")
    except Exception as e:
        logger.warning(f"Failed to pre-load embedding model: {e}. It will be loaded on first use.")


def build_index_from_list(docs: List[str], ids: Optional[List[str]] = None, name: str = "default", overwrite: bool = True):
    res = _default_index.build(docs, ids=ids, name=name, overwrite=overwrite)
    _default_index.save_docs(name)
    return res


def load_index(name: str = "default"):
    return _default_index.load(name)


def search_index(query: str, top_k: int = 5, name: str = "default"):
    return _default_index.search(query, top_k=top_k, name=name)


def generate_rag_response(query: str, top_k: int = 3, max_len: int = 200, generator=None) -> Dict[str, Any]:
    """Retrieve top_k documents and generate a response.
    
    Note: Reply generator model is disabled. Uses rule-based response with context.
    """
    hits = search_index(query, top_k=top_k)
    context = "\n\n".join([f"- {h['text']}" for h in hits if h.get('text')])
    
    # Generate response using rule-based method with context
    try:
        from backend.ai_utils import generate_reply_cached
        # Build response from context
        if context:
            response = f"Dựa trên thông tin: {context[:200]}...\n\n{generate_reply_cached(query, max_len=max_len)}"
        else:
            response = generate_reply_cached(query, max_len=max_len)
        return {"answer": response, "sources": hits}
    except Exception as e:
        logger.exception("RAG response generation failed: %s", e)
        # Simple fallback
        if context:
            return {"answer": f"Thông tin liên quan:\n{context}\n\nVề câu hỏi của bạn: {query}", "sources": hits}
        return {"answer": f"Cảm ơn bạn đã hỏi. Chúng tôi sẽ tìm hiểu thêm về: {query}", "sources": hits}


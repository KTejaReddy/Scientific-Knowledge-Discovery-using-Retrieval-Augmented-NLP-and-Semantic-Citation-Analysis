"""Embedding engine.

Uses Sentence-Transformers when installed (``requirements-ml.txt``), otherwise
falls back to a deterministic feature-hashed TF-IDF vectorizer — so the whole
platform (semantic search, RAG, similarity) works offline out of the box and
upgrades automatically when the ML extras are installed.
"""
import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.preprocessing import normalize

from app.core.config import get_settings

settings = get_settings()


class EmbeddingEngine:
    def __init__(self) -> None:
        self._model = None
        self._probed = False
        self.backend = "tfidf-hash"
        self.dim = settings.HASH_EMBEDDING_DIM

    def _ensure_transformer(self) -> None:
        if self._probed:
            return
        self._probed = True
        try:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(settings.EMBEDDING_MODEL)
            self.backend = "transformer"
            self.dim = int(self._model.get_sentence_embedding_dimension())
        except Exception:
            self._model = None

    def embed(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, self.dim), dtype=np.float32)
        self._ensure_transformer()
        if self._model is not None:
            vec = self._model.encode(
                [t or "" for t in texts], normalize_embeddings=True, show_progress_bar=False
            )
            return np.asarray(vec, dtype=np.float32)
        hv = HashingVectorizer(
            n_features=self.dim,
            ngram_range=(1, 2),
            alternate_sign=False,
            norm=None,
        )
        matrix = hv.transform([t or "" for t in texts]).astype(np.float32)
        return normalize(matrix).toarray().astype(np.float32)

    def embed_query(self, text: str) -> np.ndarray:
        return self.embed([text])[0]


_engine: EmbeddingEngine | None = None


def get_engine() -> EmbeddingEngine:
    global _engine
    if _engine is None:
        _engine = EmbeddingEngine()
    return _engine

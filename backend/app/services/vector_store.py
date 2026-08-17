"""Vector store abstraction.

Default backend is a memory-mapped numpy store (cosine search via normalized
dot products) persisted to ``data/vectors/``. The same interface can be backed
by FAISS or ChromaDB (see ``VECTOR_BACKEND``) — swap the internals, keep the API.
"""
import json
from typing import Iterable

import numpy as np

from app.core.config import get_settings
from app.services.embeddings import get_engine

settings = get_settings()


class VectorStore:
    def __init__(self, name: str = "papers") -> None:
        self.name = name
        self.ids: list[int] = []
        self.matrix: np.ndarray | None = None
        self.dim = 0
        self._npy = settings.vectors_dir / f"{name}.npy"
        self._ids = settings.vectors_dir / f"{name}_ids.json"
        self.load()

    # -- persistence -------------------------------------------------------- #
    def load(self) -> None:
        if self._npy.exists() and self._ids.exists():
            try:
                self.matrix = np.load(self._npy)
                self.ids = json.loads(self._ids.read_text())
                self.dim = int(self.matrix.shape[1]) if self.matrix.ndim == 2 else 0
            except Exception:
                self.matrix = None
                self.ids = []

    def save(self) -> None:
        if self.matrix is not None:
            np.save(self._npy, self.matrix)
            self._ids.write_text(json.dumps(self.ids))

    # -- stats -------------------------------------------------------------- #
    def count(self) -> int:
        return len(self.ids)

    def size_bytes(self) -> int:
        return int(self.matrix.nbytes) if self.matrix is not None else 0

    def backend_name(self) -> str:
        return settings.VECTOR_BACKEND

    # -- build -------------------------------------------------------------- #
    def rebuild(self, paper_ids: Iterable[int], texts: list[str]) -> None:
        engine = get_engine()
        self.ids = list(paper_ids)
        self.matrix = engine.embed(texts) if texts else np.zeros((0, engine.dim), dtype=np.float32)
        self.dim = engine.dim
        self.save()

    # -- search ------------------------------------------------------------- #
    def search(self, query_vec: np.ndarray, k: int = 10, exclude_ids: Iterable[int] | None = None) -> list[tuple[int, float]]:
        if self.matrix is None or self.count() == 0:
            return []
        exclude = set(exclude_ids or [])
        sims = self.matrix @ query_vec
        order = np.argsort(-sims)
        out: list[tuple[int, float]] = []
        for idx in order:
            pid = int(self.ids[idx])
            if pid in exclude:
                continue
            out.append((pid, float(sims[idx])))
            if len(out) >= k:
                break
        return out

    def vector_for(self, paper_id: int) -> np.ndarray | None:
        if self.matrix is None:
            return None
        try:
            idx = self.ids.index(paper_id)
        except ValueError:
            return None
        return self.matrix[idx]


_store: VectorStore | None = None


def get_vector_store() -> VectorStore:
    global _store
    if _store is None:
        _store = VectorStore()
    return _store

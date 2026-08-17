"""Background job registry — maps task types to service functions."""
from typing import Callable

from app.core.config import get_settings
from app.models.library import EmbeddingRecord, Paper
from app.services import gaps as gaps_service
from app.services import review as review_service
from app.services import topics as topics_service
from app.services.embeddings import get_engine
from app.services.vector_store import get_vector_store


def _embeddings_task(db, payload: dict, progress: Callable) -> dict:
    papers = db.query(Paper).all()
    texts = [f"{p.title}. {p.abstract or ''}" for p in papers]
    ids = [p.id for p in papers]
    engine = get_engine()
    store = get_vector_store()
    # Embed in batches but accumulate into a single matrix so the persisted
    # store always contains ALL papers (not just the last batch).
    matrix_parts = []
    for i in range(0, len(ids), 500):
        part = engine.embed(texts[i : i + 500])
        matrix_parts.append(part)
        progress(30 + int(60 * (i + len(part)) / max(1, len(ids))), f"Embedded {i + len(part)}/{len(ids)}")
    store.ids = ids
    store.matrix = (
        np.concatenate(matrix_parts, axis=0) if matrix_parts else np.zeros((0, engine.dim), dtype=np.float32)
    )
    store.dim = engine.dim
    store.save()
    # mark records
    for p in papers:
        p.embedding_status = "done"
    db.query(EmbeddingRecord).delete()
    for pid in ids:
        db.add(EmbeddingRecord(paper_id=pid, model=engine.backend, dim=engine.dim, status="done"))
    db.commit()
    progress(100, "Embeddings rebuilt")
    return {"count": len(ids), "backend": engine.backend, "dim": engine.dim}


def dispatch(task_type: str, payload: dict, db, progress: Callable) -> dict:
    registry = {
        "gap_analysis": lambda: gaps_service.detect_gaps(db, progress),
        "literature_review": lambda: review_service.generate_literature_review(
            db,
            payload.get("user_id"),
            payload.get("scope", ""),
            payload.get("focus", ""),
            payload.get("n_papers", 20),
            progress,
        ),
        "topic_model": lambda: topics_service.run_topic_model(
            db,
            payload.get("sample_size", 2500),
            payload.get("n_topics", 12),
            progress,
        ),
        "rebuild_embeddings": lambda: _embeddings_task(db, payload, progress),
    }
    if task_type not in registry:
        raise ValueError(f"Unknown task type: {task_type}")
    return registry[task_type]()

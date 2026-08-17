"""Vector database explorer: index stats, retrieval telemetry and rebuilds."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, rate_limited
from app.db.session import get_db
from app.models.analytics import Task
from app.models.library import EmbeddingRecord
from app.models.user import User
from app.services.analytics import retrieval_stats
from app.services.embeddings import get_engine
from app.services.vector_store import get_vector_store

router = APIRouter(prefix="/vector", tags=["vector"])


@router.get("/explorer")
def explorer(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    store = get_vector_store()
    engine = get_engine()
    samples = (
        db.query(EmbeddingRecord)
        .order_by(EmbeddingRecord.created_at.desc())
        .limit(6)
        .all()
    )
    return {
        "backend": store.backend_name(),
        "model": engine.backend,
        "dim": store.dim,
        "count": store.count(),
        "size_bytes": store.size_bytes(),
        "size_mb": round(store.size_bytes() / (1024 * 1024), 2),
        "indexed_papers": db.query(EmbeddingRecord).count(),
        "retrieval": retrieval_stats(db),
        "samples": [{"paper_id": r.paper_id, "model": r.model, "dim": r.dim, "status": r.status, "created_at": r.created_at.isoformat() if r.created_at else None} for r in samples],
    }


@router.post("/rebuild")
def rebuild(user: User = Depends(rate_limited("ai")), db: Session = Depends(get_db)):
    task = Task(type="rebuild_embeddings", payload={}, created_by=user.id)
    db.add(task)
    db.commit()
    db.refresh(task)
    return {"task_id": task.id, "status": task.status}

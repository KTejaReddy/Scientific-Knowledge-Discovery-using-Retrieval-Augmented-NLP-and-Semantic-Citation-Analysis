"""Semantic / hybrid / keyword / boolean search endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, rate_limited
from app.db.session import get_db
from app.models.library import Journal, Paper, Topic
from app.models.user import User
from app.schemas import SemanticSearchRequest
from app.services.analytics import search_history
from app.services.retrieval import semantic_search

router = APIRouter(prefix="/search", tags=["search"])


@router.post("/semantic")
def do_search(
    body: SemanticSearchRequest,
    user: User = Depends(rate_limited("search")),
    db: Session = Depends(get_db),
):
    if body.mode not in ("hybrid", "semantic", "keyword", "boolean"):
        raise HTTPException(status_code=422, detail="mode must be hybrid|semantic|keyword|boolean")
    filters = body.filters.model_dump(exclude_none=True)
    return semantic_search(
        db,
        body.query,
        mode=body.mode,
        filters=filters,
        page=body.page,
        page_size=body.page_size,
        user_id=user.id,
    )


@router.get("/history")
def history(user: User = Depends(get_current_user), db: Session = Depends(get_db), limit: int = 12):
    return {"items": search_history(db, user.id, limit)}


@router.get("/options")
def options(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    topics = [
        {"id": t.id, "name": t.name, "paper_count": t.paper_count, "color": t.color}
        for t in db.query(Topic).order_by(Topic.paper_count.desc()).all()
    ]
    journals = [
        {"id": j.id, "name": j.name, "field": j.field}
        for j in db.query(Journal).order_by(Journal.name).all()
    ]
    years = [y[0] for y in db.query(Paper.year).distinct().order_by(Paper.year.desc()).all()]
    return {
        "topics": topics,
        "journals": journals,
        "years": years,
        "venues": ["journal", "conference", "preprint"],
        "languages": ["en", "zh", "de", "fr", "es", "hi", "ar", "ja"],
    }

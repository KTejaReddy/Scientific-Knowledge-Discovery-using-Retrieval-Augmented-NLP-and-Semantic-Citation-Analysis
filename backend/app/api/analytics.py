"""Dashboard, rankings and author/institution/journal analytics."""
import math

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.library import Author, Institution, Journal, Paper, PaperAuthor
from app.models.user import User
from app.services.analytics import (
    author_analytics,
    dashboard_charts,
    dashboard_overview,
    institution_analytics,
    journal_analytics,
    retrieval_stats,
    search_history,
)

router = APIRouter(tags=["analytics"])


@router.get("/dashboard/overview")
def overview(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return dashboard_overview(db)


@router.get("/dashboard/charts")
def charts(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return dashboard_charts(db)


@router.get("/analytics/retrieval")
def retrieval(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return retrieval_stats(db)


@router.get("/analytics/search-history")
def search_history_route(limit: int = 12, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return {"items": search_history(db, user.id, limit)}


# --------------------------------------------------------------------------- #
# Authors
# --------------------------------------------------------------------------- #
@router.get("/authors")
def list_authors(
    page: int = 1,
    page_size: int = 20,
    q: str = "",
    sort: str = "citation_count",
    order: str = "desc",
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Author)
    if q:
        query = query.filter(Author.name.ilike(f"%{q}%"))
    sortable = {"citation_count": Author.citation_count, "h_index": Author.h_index, "name": Author.name}
    col = sortable.get(sort, Author.citation_count)
    query = query.order_by(col.asc() if order == "asc" else col.desc())
    total = query.count()
    pages = max(1, math.ceil(total / page_size))
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    out = []
    for a in items:
        pubs = db.query(func.count(PaperAuthor.id)).filter(PaperAuthor.author_id == a.id).scalar() or 0
        out.append({**a.public(), "publication_count": pubs})
    return {"items": out, "total": total, "page": page, "page_size": page_size, "pages": pages}


@router.get("/authors/{author_id}")
def author_detail(author_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    try:
        return author_analytics(db, author_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


# --------------------------------------------------------------------------- #
# Institutions
# --------------------------------------------------------------------------- #
@router.get("/institutions")
def list_institutions(
    page: int = 1,
    page_size: int = 20,
    q: str = "",
    country: str = "",
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Institution)
    if q:
        query = query.filter(Institution.name.ilike(f"%{q}%"))
    if country:
        query = query.filter(Institution.country == country)
    total = query.count()
    pages = max(1, math.ceil(total / page_size))
    items = query.order_by(Institution.name).offset((page - 1) * page_size).limit(page_size).all()
    ranked = []
    for inst in items:
        author_ids = [r[0] for r in db.query(Author.id).filter(Author.institution_id == inst.id).all()]
        paper_count = 0
        if author_ids:
            paper_count = (
                db.query(func.count(func.distinct(PaperAuthor.paper_id)))
                .filter(PaperAuthor.author_id.in_(author_ids[:900]))
                .scalar()
                or 0
            )
        ranked.append({**inst.public(), "author_count": len(author_ids), "paper_count": paper_count})
    ranked.sort(key=lambda x: -x["paper_count"])
    return {"items": ranked, "total": total, "page": page, "page_size": page_size, "pages": pages}


@router.get("/institutions/{institution_id}")
def institution_detail(institution_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    try:
        return institution_analytics(db, institution_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


# --------------------------------------------------------------------------- #
# Journals
# --------------------------------------------------------------------------- #
@router.get("/journals")
def list_journals(
    page: int = 1,
    page_size: int = 20,
    q: str = "",
    field: str = "",
    sort: str = "impact_factor",
    order: str = "desc",
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Journal)
    if q:
        query = query.filter(Journal.name.ilike(f"%{q}%"))
    if field:
        query = query.filter(Journal.field == field)
    total = query.count()
    pages = max(1, math.ceil(total / page_size))
    col = Journal.impact_factor if sort == "impact_factor" else Journal.name
    items = (
        query.order_by(col.asc() if order == "asc" else col.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    out = []
    for j in items:
        stats = (
            db.query(func.count(Paper.id), func.avg(Paper.citation_count))
            .filter(Paper.journal_id == j.id)
            .first()
        )
        out.append({**j.public(), "paper_count": stats[0] or 0, "avg_citations": round(float(stats[1] or 0), 1)})
    return {"items": out, "total": total, "page": page, "page_size": page_size, "pages": pages}


@router.get("/journals/{journal_id}")
def journal_detail(journal_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    try:
        return journal_analytics(db, journal_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

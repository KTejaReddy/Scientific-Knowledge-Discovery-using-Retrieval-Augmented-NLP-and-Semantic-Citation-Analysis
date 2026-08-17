"""Data exports: CSV (search results / papers) and literature reviews in
Markdown / DOCX / PDF."""
import csv
import io

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response, StreamingResponse
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.services.review import export_review
from app.services.retrieval import semantic_search

router = APIRouter()


def _csv_response(headers: list[str], rows: list[list], filename: str) -> StreamingResponse:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(headers)
    writer.writerows(rows)
    buffer.seek(0)
    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/search.csv")
def export_search(
    query: str,
    mode: str = "hybrid",
    limit: int = 100,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = semantic_search(db, query, mode=mode, filters={}, page=1, page_size=min(limit, 200), user_id=user.id)
    headers = ["title", "year", "citations", "similarity", "journal", "topic", "authors", "doi", "summary"]
    rows = [
        [
            p["title"],
            p["year"],
            p["citation_count"],
            p.get("similarity", ""),
            p.get("journal", ""),
            p.get("topic", ""),
            "; ".join(a["name"] for a in p["authors"][:5]),
            p.get("doi", ""),
            (p.get("summary") or "")[:200],
        ]
        for p in result["items"]
    ]
    return _csv_response(headers, rows, "search-results.csv")


@router.get("/reviews/{review_id}/export")
def review_export(review_id: int, format: str = "markdown", user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from app.models.workspace import Review

    review = db.get(Review, review_id)
    if review is None or review.user_id != user.id:
        raise HTTPException(status_code=404, detail="Review not found")
    try:
        data, media, filename = export_review(db, review_id, format)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    return Response(content=data, media_type=media, headers={"Content-Disposition": f"attachment; filename={filename}"})

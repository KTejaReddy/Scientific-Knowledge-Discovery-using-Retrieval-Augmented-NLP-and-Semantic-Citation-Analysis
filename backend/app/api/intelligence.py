"""Intelligence endpoints: topics, trends, gaps, comparison, literature
reviews, summarization and the research timeline."""
from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import case, func
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, rate_limited
from app.db.session import get_db
from app.models.analytics import Task
from app.models.library import Paper, Topic
from app.models.user import User
from app.models.workspace import Review
from app.schemas import ReviewRequest, TaskCreate
from app.services import compare as compare_service
from app.services import gaps as gaps_service
from app.services import review as review_service
from app.services import summarize as summarize_service
from app.services import topics as topics_service
from app.services import trends as trends_service

router = APIRouter(tags=["intelligence"])


def _submit_task(db, user: User, task_type: str, payload: dict) -> dict:
    task = Task(type=task_type, payload=payload, created_by=user.id)
    db.add(task)
    db.commit()
    db.refresh(task)
    return {"task_id": task.id, "status": task.status}


@router.get("/tasks/{task_id}")
def task_status(task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return {
        "id": task.id,
        "type": task.type,
        "status": task.status,
        "progress": task.progress,
        "message": task.message,
        "result": task.result,
        "error": task.error,
        "created_at": task.created_at.isoformat() if task.created_at else None,
        "finished_at": task.finished_at.isoformat() if task.finished_at else None,
    }


# --------------------------------------------------------------------------- #
# Topics
# --------------------------------------------------------------------------- #
@router.get("/topics")
def topics(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return {"items": topics_service.topic_overview(db)}


@router.get("/topics/evolution")
def topic_evolution(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return {"items": topics_service.topic_evolution(db)}


@router.get("/topics/{topic_id}")
def topic_detail(topic_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    topic = db.get(Topic, topic_id)
    if topic is None:
        raise HTTPException(status_code=404, detail="Topic not found")
    papers = (
        db.query(Paper)
        .filter(Paper.topic_id == topic_id)
        .order_by(Paper.citation_count.desc())
        .limit(20)
        .all()
    )
    from app.services.serializers import paper_payload

    return {**topic.public(), "papers": [paper_payload(db, p, with_related=False) for p in papers]}


@router.post("/topics/run-model")
def run_topic_model(body: TaskCreate, user: User = Depends(rate_limited("ai")), db: Session = Depends(get_db)):
    return _submit_task(db, user, "topic_model", body.payload or {"n_topics": 12})


# --------------------------------------------------------------------------- #
# Trends
# --------------------------------------------------------------------------- #
@router.get("/trends/publications")
def trends_publications(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return trends_service.publication_trends(db)


@router.get("/trends/emerging")
def trends_emerging(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return {"items": trends_service.emerging_topics(db)}


@router.get("/trends/keywords")
def trends_keywords(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return {"items": trends_service.keyword_trends(db)}


@router.get("/trends/forecast")
def trends_forecast(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return {"items": trends_service.forecast(db)}


# --------------------------------------------------------------------------- #
# Gaps
# --------------------------------------------------------------------------- #
@router.get("/gaps")
def gaps(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    from app.models.analytics import ResearchGap

    rows = (
        db.query(ResearchGap)
        .order_by(case((ResearchGap.severity == "high", 0), (ResearchGap.severity == "medium", 1), else_=2))
        .limit(80)
        .all()
    )
    return {
        "items": [
            {
                "id": g.id,
                "topic_id": g.topic_id,
                "topic_name": g.topic_name,
                "title": g.title,
                "description": g.description,
                "kind": g.kind,
                "severity": g.severity,
                "evidence_count": g.evidence_count,
                "opportunities": g.opportunities or [],
            }
            for g in rows
        ],
        "summary": {
            "total": len(rows),
            "by_kind": defaultdict(int, {k: sum(1 for g in rows if g.kind == k) for k in ("under_explored", "missing_comparison", "open_challenge")}),
            "by_severity": defaultdict(int, {k: sum(1 for g in rows if g.severity == k) for k in ("high", "medium", "low")}),
        },
    }


@router.post("/gaps/analyze")
def run_gap_analysis(body: TaskCreate, user: User = Depends(rate_limited("ai")), db: Session = Depends(get_db)):
    return _submit_task(db, user, "gap_analysis", body.payload or {})


@router.get("/gaps/report")
def gaps_report(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return {"markdown": gaps_service.gap_report_markdown(db)}


# --------------------------------------------------------------------------- #
# Compare / summarize
# --------------------------------------------------------------------------- #
@router.post("/compare")
def compare(
    paper_ids: list[int] = Query(...),
    user: User = Depends(rate_limited("ai")),
    db: Session = Depends(get_db),
):
    if not 2 <= len(paper_ids) <= 6:
        raise HTTPException(status_code=422, detail="Select between 2 and 6 papers")
    return compare_service.compare_papers(db, paper_ids)


@router.get("/summarize/{paper_id}")
def summarize(paper_id: int, user: User = Depends(rate_limited("ai")), db: Session = Depends(get_db)):
    paper = db.get(Paper, paper_id)
    if paper is None:
        raise HTTPException(status_code=404, detail="Paper not found")
    return {"paper_id": paper_id, "summary": summarize_service.summarize_paper(db, paper)}


# --------------------------------------------------------------------------- #
# Literature reviews
# --------------------------------------------------------------------------- #
@router.get("/reviews")
def reviews(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(Review)
        .filter(Review.user_id == user.id)
        .order_by(Review.created_at.desc())
        .limit(30)
        .all()
    )
    return {
        "items": [
            {
                "id": r.id,
                "title": r.title,
                "scope": r.scope,
                "n_papers": r.n_papers,
                "status": r.status,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ]
    }


@router.post("/reviews")
def create_review(
    body: ReviewRequest,
    user: User = Depends(rate_limited("ai")),
    db: Session = Depends(get_db),
):
    try:
        result = review_service.generate_literature_review(db, user.id, body.scope, body.focus, body.n_papers)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    return result


@router.get("/reviews/{review_id}")
def review_detail(review_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    review = db.get(Review, review_id)
    if review is None or review.user_id != user.id:
        raise HTTPException(status_code=404, detail="Review not found")
    return {
        "id": review.id,
        "title": review.title,
        "scope": review.scope,
        "sections": review.content.get("sections", []),
        "markdown": review.markdown,
        "created_at": review.created_at.isoformat() if review.created_at else None,
    }


# --------------------------------------------------------------------------- #
# Timeline
# --------------------------------------------------------------------------- #
@router.get("/timeline")
def timeline(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.query(Paper.year, func.count(Paper.id), func.avg(Paper.citation_count)).group_by(Paper.year).all()
    topics = db.query(Topic).order_by(Topic.paper_count.desc()).limit(8).all()
    topic_rows = (
        db.query(Paper.year, Paper.topic_id, func.count(Paper.id))
        .group_by(Paper.year, Paper.topic_id)
        .all()
    )
    topic_names = {t.id: t.name for t in topics}
    topic_series: dict[int, dict[int, int]] = defaultdict(lambda: defaultdict(int))
    for year, tid, count in topic_rows:
        if tid in topic_names:
            topic_series[tid][year] = count
    return {
        "years": [
            {
                "year": y,
                "papers": c,
                "avg_citations": round(float(avg or 0), 1),
                "topics": [
                    {"name": topic_names[tid], "count": topic_series[tid].get(y, 0)}
                    for tid in topic_names
                ],
            }
            for y, c, avg in sorted(rows)
        ]
    }

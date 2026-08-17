"""Citation network + knowledge graph endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.library import Paper
from app.models.user import User
from app.services.citation import get_citation_graph
from app.services.knowledge_graph import build_knowledge_graph

router = APIRouter(prefix="/graph", tags=["graph"])


@router.get("/citation/ego")
def ego(
    paper_id: int,
    depth: int = 2,
    max_nodes: int = 160,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if db.get(Paper, paper_id) is None:
        raise HTTPException(status_code=404, detail="Paper not found")
    return get_citation_graph(db).ego(paper_id, depth, max_nodes)


@router.get("/citation/metrics")
def metrics(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return get_citation_graph(db).metrics()


@router.get("/citation/pagerank")
def pagerank(n: int = 20, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return {"items": get_citation_graph(db).pagerank(n)}


@router.get("/citation/communities")
def communities(n: int = 12, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return {"items": get_citation_graph(db).communities(n)}


@router.get("/citation/path")
def path(a: int, b: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return get_citation_graph(db).shortest_path(a, b)


@router.get("/citation/co-citation")
def co_citation(paper_id: int, limit: int = 8, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return {"items": get_citation_graph(db).co_citation(paper_id, limit)}


@router.get("/citation/coupling")
def coupling(paper_id: int, limit: int = 8, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return {"items": get_citation_graph(db).coupling(paper_id, limit)}


@router.get("/knowledge")
def knowledge(
    paper_id: int | None = None,
    topic_id: int | None = None,
    limit: int = 80,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return build_knowledge_graph(db, paper_id=paper_id, topic_id=topic_id, limit=limit)

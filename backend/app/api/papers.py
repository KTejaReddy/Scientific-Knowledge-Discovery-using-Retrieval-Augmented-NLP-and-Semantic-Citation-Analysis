"""Paper repository: CRUD, PDF upload, indexing and related-paper discovery."""
import math
import os

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.deps import get_current_user, require_roles
from app.core.logging import audit
from app.db.session import get_db
from app.models.library import (
    Author,
    Chunk,
    Citation,
    EmbeddingRecord,
    Journal,
    Paper,
    PaperAuthor,
    Topic,
)
from app.models.user import User
from app.schemas import PaperCreate
from app.services.embeddings import get_engine
from app.services.nlp import chunk_text, cue_sentences, extract_keywords, split_sentences
from app.services.pdf import extract_pdf_text, guess_metadata
from app.services.retrieval import related_papers
from app.services.serializers import paper_payload
from app.services.vector_store import get_vector_store

settings = get_settings()
router = APIRouter(prefix="/papers", tags=["papers"])

_CONTRIB_CUES = ["we propose", "we introduce", "we present", "contribution", "state-of-the-art", "achieve", "outperform", "novel"]


def _find_topic(db, text: str) -> Topic | None:
    lowered = text.lower()
    best, best_hits = None, 0
    for t in db.query(Topic).all():
        hits = sum(1 for k in (t.keywords or []) if k in lowered)
        if hits > best_hits:
            best, best_hits = t, hits
    return best if best_hits > 0 else None


def _find_or_create_journal(db, name: str) -> Journal | None:
    if not name:
        return None
    j = db.query(Journal).filter(Journal.name.ilike(name)).first()
    if j is None:
        j = Journal(name=name)
        db.add(j)
        db.commit()
        db.refresh(j)
    return j


def _attach_authors(db, paper: Paper, names: list[str]) -> None:
    for pos, name in enumerate(names):
        name = name.strip()
        if not name:
            continue
        author = db.query(Author).filter(Author.name == name).first()
        if author is None:
            author = Author(name=name)
            db.add(author)
            db.commit()
            db.refresh(author)
        db.add(PaperAuthor(paper_id=paper.id, author_id=author.id, position=pos))


def index_paper(db, paper: Paper, text: str | None = None) -> None:
    """Chunk + embed a single paper and append it to the vector store."""
    text = text or f"{paper.title}. {paper.abstract or ''}"
    chunks = chunk_text(text, max_chars=1100)[:4]
    for ci, c in enumerate(chunks):
        db.add(Chunk(paper_id=paper.id, idx=ci, text=c, tokens=len(c.split())))
    paper.chunk_count = len(chunks)
    sentences = split_sentences(paper.abstract)
    if sentences:
        paper.summary = " ".join(sentences[:2])[:420]
    paper.key_contributions = [s[:280] for s in cue_sentences(paper.abstract, _CONTRIB_CUES)][:3] or []
    engine = get_engine()
    vec = engine.embed_query(text)
    store = get_vector_store()
    if paper.id not in store.ids:
        store.ids.append(paper.id)
        if store.matrix is None or store.matrix.shape[0] == 0:
            store.matrix = vec.reshape(1, -1)
        else:
            store.matrix = __import__("numpy").vstack([store.matrix, vec.reshape(1, -1)])
        store.dim = engine.dim
        store.save()
    paper.embedding_status = "done"
    db.add(EmbeddingRecord(paper_id=paper.id, model=engine.backend, dim=engine.dim, status="done"))
    db.commit()


@router.get("")
def list_papers(
    request: Request,
    page: int = 1,
    page_size: int = 12,
    q: str = "",
    sort: str = "citation_count",
    order: str = "desc",
    year_from: int | None = None,
    year_to: int | None = None,
    topic_id: int | None = None,
    journal_id: int | None = None,
    venue_type: str = "",
    min_citations: int | None = None,
    author: str = "",
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Paper)
    if q:
        like = or_(Paper.title.ilike(f"%{q}%"), Paper.abstract.ilike(f"%{q}%"))
        query = query.filter(like)
    if year_from:
        query = query.filter(Paper.year >= year_from)
    if year_to:
        query = query.filter(Paper.year <= year_to)
    if topic_id:
        query = query.filter(Paper.topic_id == topic_id)
    if journal_id:
        query = query.filter(Paper.journal_id == journal_id)
    if venue_type:
        query = query.filter(Paper.venue_type == venue_type)
    if min_citations:
        query = query.filter(Paper.citation_count >= min_citations)
    if author:
        subq = (
            db.query(PaperAuthor.paper_id)
            .join(Author, Author.id == PaperAuthor.author_id)
            .filter(Author.name.ilike(f"%{author}%"))
        )
        query = query.filter(Paper.id.in_(subq))
    sortable = {
        "citation_count": Paper.citation_count,
        "year": Paper.year,
        "title": Paper.title,
        "download_count": Paper.download_count,
        "created_at": Paper.created_at,
    }
    col = sortable.get(sort, Paper.citation_count)
    query = query.order_by(col.asc() if order == "asc" else col.desc())
    total = query.count()
    pages = max(1, math.ceil(total / page_size))
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {
        "items": [paper_payload(db, p, with_related=False) for p in items],
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": pages,
    }


@router.post("")
def create_paper(
    body: PaperCreate,
    request: Request,
    user: User = Depends(require_roles("admin", "researcher", "professor")),
    db: Session = Depends(get_db),
):
    topic = _find_topic(db, f"{body.title} {' '.join(body.keywords)}")
    journal = _find_or_create_journal(db, body.journal or "")
    paper = Paper(
        title=body.title,
        abstract=body.abstract,
        doi=body.doi,
        year=body.year,
        language=body.language,
        keywords=[k for k in body.keywords if k][:12] or extract_keywords(f"{body.title} {body.abstract}", 6),
        venue_type=body.venue_type,
        journal_id=journal.id if journal else None,
        conference=body.conference,
        topic_id=topic.id if topic else None,
        source="upload",
        uploaded_by=user.id,
    )
    db.add(paper)
    db.commit()
    db.refresh(paper)
    _attach_authors(db, paper, body.authors)
    index_paper(db, paper)
    audit(db, user.id, "papers.create", "paper", str(paper.id), {"title": paper.title}, request.client.host if request.client else "")
    return paper_payload(db, paper)


@router.post("/upload")
async def upload_pdf(
    request: Request,
    file: UploadFile = File(...),
    user: User = Depends(require_roles("admin", "researcher", "professor")),
    db: Session = Depends(get_db),
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    data = await file.read()
    if len(data) > settings.MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"File exceeds {settings.MAX_UPLOAD_MB}MB limit")
    try:
        text = extract_pdf_text(data)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    meta = guess_metadata(text)
    title = meta["title"][:480]
    abstract = " ".join(text.split())[:4000]
    topic = _find_topic(db, abstract)
    paper = Paper(
        title=title,
        abstract=abstract,
        year=meta["year"] or 2024,
        keywords=extract_keywords(abstract, 8),
        topic_id=topic.id if topic else None,
        source="pdf",
        uploaded_by=user.id,
    )
    db.add(paper)
    db.commit()
    db.refresh(paper)
    filename = f"{paper.id}.pdf"
    path = settings.uploads_dir / filename
    path.write_bytes(data)
    paper.pdf_path = str(path)
    index_paper(db, paper, text[:8000])
    audit(db, user.id, "papers.upload", "paper", str(paper.id), {"file": file.filename}, request.client.host if request.client else "")
    return paper_payload(db, paper)


@router.get("/{paper_id}")
def get_paper(paper_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    paper = db.get(Paper, paper_id)
    if paper is None:
        raise HTTPException(status_code=404, detail="Paper not found")
    payload = paper_payload(db, paper)
    payload["references"] = []
    rows = (
        db.query(Paper)
        .join(Citation, Citation.cited_paper_id == Paper.id)
        .filter(Citation.paper_id == paper_id)
        .all()
    )
    payload["references"] = [
        {"id": p.id, "title": p.title, "year": p.year, "citation_count": p.citation_count, "authors": [a.name for a in db.query(Author).join(PaperAuthor, PaperAuthor.author_id == Author.id).filter(PaperAuthor.paper_id == p.id).limit(3).all()]}
        for p in rows[:30]
    ]
    payload["citing_papers"] = []
    rows2 = (
        db.query(Paper)
        .join(Citation, Citation.paper_id == Paper.id)
        .filter(Citation.cited_paper_id == paper_id)
        .all()
    )
    payload["citing_papers"] = [
        {"id": p.id, "title": p.title, "year": p.year, "citation_count": p.citation_count}
        for p in rows2[:30]
    ]
    payload["chunks"] = [
        {"idx": c.idx, "text": c.text, "tokens": c.tokens}
        for c in db.query(Chunk).filter(Chunk.paper_id == paper_id).order_by(Chunk.idx).limit(8).all()
    ]
    return payload


@router.put("/{paper_id}")
def update_paper(
    paper_id: int,
    body: PaperCreate,
    request: Request,
    user: User = Depends(require_roles("admin", "researcher", "professor")),
    db: Session = Depends(get_db),
):
    paper = db.get(Paper, paper_id)
    if paper is None:
        raise HTTPException(status_code=404, detail="Paper not found")
    paper.title = body.title
    paper.abstract = body.abstract
    paper.doi = body.doi
    paper.year = body.year
    paper.keywords = body.keywords
    paper.venue_type = body.venue_type
    paper.conference = body.conference
    topic = _find_topic(db, f"{body.title} {body.abstract}")
    paper.topic_id = topic.id if topic else None
    db.commit()
    audit(db, user.id, "papers.update", "paper", str(paper_id), {}, request.client.host if request.client else "")
    return paper_payload(db, paper)


@router.delete("/{paper_id}")
def delete_paper(
    paper_id: int,
    request: Request,
    user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    paper = db.get(Paper, paper_id)
    if paper is None:
        raise HTTPException(status_code=404, detail="Paper not found")
    db.query(Citation).filter(or_(Citation.paper_id == paper_id, Citation.cited_paper_id == paper_id)).delete()
    db.query(Chunk).filter(Chunk.paper_id == paper_id).delete()
    db.query(PaperAuthor).filter(PaperAuthor.paper_id == paper_id).delete()
    db.delete(paper)
    db.commit()
    store = get_vector_store()
    if paper_id in store.ids:
        idx = store.ids.index(paper_id)
        store.ids.pop(idx)
        store.matrix = __import__("numpy").delete(store.matrix, idx, axis=0)
        store.save()
    audit(db, user.id, "papers.delete", "paper", str(paper_id), {}, request.client.host if request.client else "")
    return {"ok": True}


@router.get("/{paper_id}/related")
def paper_related(paper_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return {"items": related_papers(db, paper_id, limit=6)}

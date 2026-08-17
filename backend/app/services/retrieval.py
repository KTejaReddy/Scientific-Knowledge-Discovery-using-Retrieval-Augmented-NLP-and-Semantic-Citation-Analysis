"""Semantic / hybrid / keyword / boolean retrieval engine.

Pipeline: SQL candidate selection (filters) -> vector similarity (semantic)
+ token-overlap keyword score -> weighted hybrid fusion -> citation-boosted
reranking -> payload serialization + search logging.
"""
import math
import re
import time

from sqlalchemy import and_, or_

from app.models.analytics import SearchLog
from app.models.library import Author, Paper, PaperAuthor
from app.services.embeddings import get_engine
from app.services.nlp import is_stopword, tokenize
from app.services.serializers import paper_payload
from app.services.vector_store import get_vector_store

_W_QUERY = re.compile(r"\s+")


def _base_filters(db, filters: dict | None) -> list:
    f = filters or {}
    conds = []
    if f.get("year_from"):
        conds.append(Paper.year >= int(f["year_from"]))
    if f.get("year_to"):
        conds.append(Paper.year <= int(f["year_to"]))
    if f.get("topic_id"):
        conds.append(Paper.topic_id == int(f["topic_id"]))
    if f.get("journal_id"):
        conds.append(Paper.journal_id == int(f["journal_id"]))
    if f.get("language"):
        conds.append(Paper.language == f["language"])
    if f.get("venue_type"):
        conds.append(Paper.venue_type == f["venue_type"])
    if f.get("min_citations"):
        conds.append(Paper.citation_count >= int(f["min_citations"]))
    if f.get("author"):
        subq = (
            db.query(PaperAuthor.paper_id)
            .join(Author, Author.id == PaperAuthor.author_id)
            .filter(Author.name.ilike(f"%{f['author']}%"))
        )
        conds.append(Paper.id.in_(subq))
    return conds


def _keyword_score(query_tokens: list[str], text: str) -> float:
    if not query_tokens:
        return 0.0
    tokens = set(tokenize(text))
    overlap = sum(1 for t in query_tokens if t in tokens)
    return overlap / len(query_tokens)


def _combine(mode: str, vec: float, kw: float) -> float:
    if mode == "semantic":
        return vec
    if mode == "keyword":
        return kw
    return 0.6 * vec + 0.4 * kw


def _boolean_ids(db, query: str, filters: list):
    """Parse AND/OR/NOT into SQL predicates; returns list of Paper objects."""
    tokens = _W_QUERY.split(query.replace("-", " -"))
    must, any_, not_ = [], [], []
    prev: str | None = None
    for raw in tokens:
        t = raw.strip()
        if not t:
            continue
        up = t.upper()
        if up == "AND":
            prev = "must"
            continue
        if up == "OR":
            prev = "any"
            continue
        if up == "NOT" or t.startswith("-"):
            not_.append(t.lstrip("-"))
            prev = "not"
            continue
        if prev == "any":
            any_.append(t)
        elif prev == "not":
            not_.append(t)
        else:
            must.append(t)
        prev = "must"

    def term_cond(term: str):
        return or_(Paper.title.ilike(f"%{term}%"), Paper.abstract.ilike(f"%{term}%"))

    conds = list(filters)
    if must:
        conds.append(and_(*(term_cond(t) for t in must)))
    if any_:
        conds.append(or_(*(term_cond(t) for t in any_)))
    for t in not_:
        conds.append(~Paper.title.ilike(f"%{t}%"))
        conds.append(~Paper.abstract.ilike(f"%{t}%"))
    return db.query(Paper).filter(and_(*conds)).all()


def semantic_search(
    db,
    query: str,
    mode: str = "hybrid",
    filters: dict | None = None,
    page: int = 1,
    page_size: int = 10,
    user_id: int | None = None,
) -> dict:
    t0 = time.perf_counter()
    filters = filters or {}
    base_conds = _base_filters(db, filters)

    # Candidate id set that passes SQL filters (used to gate vector hits).
    filtered_ids: set[int] | None = None
    if base_conds:
        filtered_ids = {r[0] for r in db.query(Paper.id).filter(and_(*base_conds)).all()}

    qtokens = [t for t in tokenize(query) if not is_stopword(t)]

    # -- keyword / boolean candidates ------------------------------------- #
    kw_pool: list[Paper] = []
    if mode == "boolean":
        kw_pool = _boolean_ids(db, query, base_conds)
    elif mode in ("hybrid", "keyword"):
        if qtokens:
            like = []
            for t in qtokens[:5]:
                like.append(Paper.title.ilike(f"%{t}%"))
                like.append(Paper.abstract.ilike(f"%{t}%"))
            kw_pool = (
                db.query(Paper)
                .filter(and_(*base_conds), or_(*like))
                .order_by(Paper.citation_count.desc())
                .limit(400)
                .all()
            )
        else:
            kw_pool = (
                db.query(Paper)
                .filter(and_(*base_conds))
                .order_by(Paper.citation_count.desc())
                .limit(100)
                .all()
            )

    # -- vector candidates --------------------------------------------------- #
    vec_scores: dict[int, float] = {}
    if mode in ("hybrid", "semantic"):
        engine = get_engine()
        store = get_vector_store()
        if store.count():
            qvec = engine.embed_query(query)
            hits = store.search(qvec, k=min(300, max(60, page_size * 20)))
            for pid, score in hits:
                if filtered_ids is None or pid in filtered_ids:
                    vec_scores[pid] = score

    # -- fusion --------------------------------------------------------------- #
    scored: list[tuple[Paper, float]] = []
    seen: set[int] = set()
    for p in kw_pool:
        seen.add(p.id)
        kw = _keyword_score(qtokens, f"{p.title} {p.abstract} {' '.join(p.keywords or [])}")
        scored.append((p, _combine(mode, vec_scores.get(p.id, 0.0), kw)))
    for pid, vec in vec_scores.items():
        if pid in seen:
            continue
        p = db.get(Paper, pid)
        if p is not None:
            scored.append((p, _combine(mode, vec, 0.0)))

    # citation-boosted reranking
    for p, s in scored:
        s += min(0.15, math.log1p(p.citation_count) * 0.012)
    scored.sort(key=lambda x: -x[1])

    total = len(scored)
    pages = max(1, math.ceil(total / page_size))
    start = (page - 1) * page_size
    batch = scored[start : start + page_size]
    items = [paper_payload(db, p, score) for p, score in batch]

    latency_ms = int((time.perf_counter() - t0) * 1000)
    top_score = batch[0][1] if batch else 0.0
    if user_id is not None:
        db.add(
            SearchLog(
                user_id=user_id,
                query=query[:500],
                mode=mode,
                result_count=min(total, 9999),
                top_score=round(top_score, 4),
                latency_ms=latency_ms,
            )
        )
        db.commit()

    return {
        "query": query,
        "mode": mode,
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": pages,
        "latency_ms": latency_ms,
        "top_score": round(top_score, 4),
    }


def related_papers(db, paper_id: int, limit: int = 6) -> list[dict]:
    """Semantic similarity-based related papers."""
    store = get_vector_store()
    paper = db.get(Paper, paper_id)
    if paper is None:
        return []
    engine = get_engine()
    qvec = engine.embed_query(f"{paper.title} {paper.abstract}")
    hits = store.search(qvec, k=limit + 1, exclude_ids=[paper_id])
    return [paper_payload(db, db.get(Paper, pid), score, with_related=False) for pid, score in hits]

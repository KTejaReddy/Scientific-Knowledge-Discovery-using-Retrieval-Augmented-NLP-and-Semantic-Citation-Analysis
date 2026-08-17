"""Analytics: dashboard aggregates, rankings and entity profiles."""
from collections import defaultdict

from sqlalchemy import func

from app.models.analytics import SearchLog
from app.models.workspace import ChatMessage
from app.models.library import Author, Citation, Institution, Journal, Paper, PaperAuthor, Topic
from app.models.user import User
from app.services.serializers import paper_payload
from app.services.vector_store import get_vector_store
from app.seed.vocab import CONCEPTS, DATASETS, METHODS


def dashboard_overview(db) -> dict:
    papers = db.query(Paper).count()
    authors = db.query(Author).count()
    institutions = db.query(Institution).count()
    journals = db.query(Journal).count()
    topics = db.query(Topic).count()
    citations = db.query(Citation).count()
    embeddings = db.query(Paper).filter(Paper.embedding_status == "done").count()
    ai_requests = db.query(ChatMessage).count()
    search_requests = db.query(SearchLog).count()

    store = get_vector_store()
    vec_size = store.size_bytes()
    avg_retrieval = db.query(func.avg(SearchLog.latency_ms)).scalar() or 0.0
    top_score = db.query(func.avg(SearchLog.top_score)).scalar() or 0.0
    kg_nodes = papers + authors + institutions + topics + len(METHODS) + len(DATASETS) + len(CONCEPTS)

    users = db.query(User).count()
    recent_papers = (
        db.query(Paper)
        .order_by(Paper.created_at.desc())
        .limit(8)
        .all()
    )
    return {
        "papers": papers,
        "authors": authors,
        "institutions": institutions,
        "journals": journals,
        "topics": topics,
        "citations": citations,
        "embeddings": embeddings,
        "embedding_backend": store.backend_name(),
        "vector_dim": store.dim,
        "vector_size_bytes": vec_size,
        "vector_size_mb": round(vec_size / (1024 * 1024), 2),
        "kg_nodes": kg_nodes,
        "ai_requests": ai_requests,
        "search_requests": search_requests,
        "users": users,
        "avg_retrieval_ms": round(float(avg_retrieval or 0), 1),
        "semantic_accuracy": round(float(top_score or 0), 4),
        "recent_papers": [paper_payload(db, p, with_related=False) for p in recent_papers],
    }


def dashboard_charts(db) -> dict:
    paper_rows = db.query(Paper.year, func.count(Paper.id)).group_by(Paper.year).all()
    cit_rows = db.query(Paper.year, func.sum(Paper.citation_count)).group_by(Paper.year).all()
    papers = {y: c for y, c in paper_rows}
    cites = {y: int(c or 0) for y, c in cit_rows}
    years = sorted(set(papers) | set(cites))

    topics = (
        db.query(Topic.name, Topic.paper_count)
        .order_by(Topic.paper_count.desc())
        .limit(12)
        .all()
    )
    institutions = (
        db.query(Institution.id, Institution.name, func.count(Paper.id).label("cnt"))
        .join(Author, Author.institution_id == Institution.id)
        .join(PaperAuthor, PaperAuthor.author_id == Author.id)
        .group_by(Institution.id)
        .order_by(func.count(Paper.id).desc())
        .limit(10)
        .all()
    )
    authors = (
        db.query(Author.name, Author.citation_count)
        .order_by(Author.citation_count.desc())
        .limit(10)
        .all()
    )
    journals = (
        db.query(Journal.name, func.avg(Paper.citation_count).label("impact"))
        .join(Paper, Paper.journal_id == Journal.id)
        .group_by(Journal.id)
        .order_by(func.avg(Paper.citation_count).desc())
        .limit(10)
        .all()
    )
    venue_rows = db.query(Paper.year, Paper.venue_type, func.count(Paper.id)).group_by(Paper.year, Paper.venue_type).all()
    venues: dict[str, list[dict]] = defaultdict(list)
    for y, vt, c in venue_rows:
        venues[vt].append({"year": y, "count": c})

    return {
        "research_growth": [{"year": y, "count": papers.get(y, 0)} for y in years],
        "citation_growth": [{"year": y, "count": cites.get(y, 0)} for y in years],
        "publication_timeline": [
            {"year": y, "journal": venues.get("journal", []), "conference": venues.get("conference", []), "preprint": venues.get("preprint", [])}
            for y in years
        ],
        "topic_distribution": [{"name": n, "value": c} for n, c in topics],
        "institution_rankings": [{"name": n[:36], "value": c} for _id, n, c in institutions],
        "author_rankings": [{"name": n, "value": c} for n, c in authors],
        "journal_impact": [{"name": n[:32], "value": round(c or 0, 1)} for n, c in journals],
    }


def author_analytics(db, author_id: int) -> dict:
    author = db.get(Author, author_id)
    if author is None:
        raise ValueError("Author not found")
    rows = (
        db.query(Paper, PaperAuthor.position)
        .join(PaperAuthor, PaperAuthor.paper_id == Paper.id)
        .filter(PaperAuthor.author_id == author_id)
        .order_by(Paper.year.desc())
        .all()
    )
    papers = [p for p, _ in rows]
    citations = [p.citation_count for p in papers]
    h_index = 0
    for c in sorted(citations, reverse=True):
        if c > h_index:
            h_index += 1
        else:
            break

    # co-authors
    co: dict[int, dict] = {}
    for p, _ in rows:
        co_rows = (
            db.query(Author)
            .join(PaperAuthor, PaperAuthor.author_id == Author.id)
            .filter(PaperAuthor.paper_id == p.id, Author.id != author_id)
            .all()
        )
        for a in co_rows:
            co.setdefault(a.id, {"id": a.id, "name": a.name, "institution": a.affiliation, "papers": 0, "citations": 0})
            co[a.id]["papers"] += 1
            co[a.id]["citations"] += p.citation_count
    coauthors = sorted(co.values(), key=lambda x: -x["papers"])[:20]

    timeline = defaultdict(int)
    for p in papers:
        timeline[p.year] += 1

    areas = sorted({kw for p in papers for kw in (p.keywords or [])}, key=len)[:10]
    return {
        "author": author.public(),
        "h_index": h_index,
        "publication_count": len(papers),
        "citation_count": sum(citations),
        "avg_citations": round(sum(citations) / max(1, len(papers)), 1),
        "timeline": [{"year": y, "count": c} for y, c in sorted(timeline.items())],
        "coauthors": coauthors,
        "research_areas": areas,
        "papers": [paper_payload(db, p, with_related=False) for p in papers[:12]],
        "collaboration_graph": {
            "nodes": [{"id": f"a{author.id}", "label": author.name, "type": "author"}] + [{"id": f"a{c['id']}", "label": c["name"], "type": "coauthor"} for c in coauthors[:15]],
            "edges": [{"source": f"a{author.id}", "target": f"a{c['id']}", "relation": "collaborates_with"} for c in coauthors[:15]],
        },
    }


def institution_analytics(db, institution_id: int) -> dict:
    inst = db.get(Institution, institution_id)
    if inst is None:
        raise ValueError("Institution not found")
    author_ids = [a[0] for a in db.query(Author.id).filter(Author.institution_id == institution_id).all()]
    papers = (
        db.query(Paper)
        .join(PaperAuthor, PaperAuthor.paper_id == Paper.id)
        .filter(PaperAuthor.author_id.in_(author_ids))
        .all()
    )
    paper_ids = {p.id for p in papers}
    citations = db.query(Citation).filter(Citation.paper_id.in_(paper_ids)).count()
    papers = sorted(papers, key=lambda p: -p.citation_count)
    top_authors = (
        db.query(Author.name, Author.citation_count, func.count(PaperAuthor.paper_id).label("cnt"))
        .join(PaperAuthor, PaperAuthor.author_id == Author.id)
        .filter(Author.institution_id == institution_id)
        .group_by(Author.id)
        .order_by(func.count(PaperAuthor.paper_id).desc())
        .limit(10)
        .all()
    )
    top_journals = (
        db.query(Journal.name, func.count(Paper.id).label("cnt"))
        .join(Paper, Paper.journal_id == Journal.id)
        .filter(Paper.id.in_(paper_ids))
        .group_by(Journal.id)
        .order_by(func.count(Paper.id).desc())
        .limit(8)
        .all()
    )
    topics = (
        db.query(Topic.name, func.count(Paper.id).label("cnt"))
        .join(Paper, Paper.topic_id == Topic.id)
        .filter(Paper.id.in_(paper_ids))
        .group_by(Topic.id)
        .order_by(func.count(Paper.id).desc())
        .limit(8)
        .all()
    )
    return {
        "institution": inst.public(),
        "author_count": len(author_ids),
        "paper_count": len(papers),
        "citation_count": citations,
        "top_authors": [{"name": n, "citations": c, "papers": cnt} for n, c, cnt in top_authors],
        "top_journals": [{"name": n, "papers": c} for n, c in top_journals],
        "topics": [{"name": n, "papers": c} for n, c in topics],
        "top_papers": [paper_payload(db, p, with_related=False) for p in papers[:8]],
    }


def journal_analytics(db, journal_id: int) -> dict:
    journal = db.get(Journal, journal_id)
    if journal is None:
        raise ValueError("Journal not found")
    papers = db.query(Paper).filter(Paper.journal_id == journal_id).order_by(Paper.citation_count.desc()).all()
    total_cites = sum(p.citation_count for p in papers)
    timeline = defaultdict(int)
    for p in papers:
        timeline[p.year] += 1
    topics = (
        db.query(Topic.name, func.count(Paper.id).label("cnt"))
        .join(Paper, Paper.topic_id == Topic.id)
        .filter(Paper.journal_id == journal_id)
        .group_by(Topic.id)
        .order_by(func.count(Paper.id).desc())
        .limit(8)
        .all()
    )
    return {
        "journal": journal.public(),
        "paper_count": len(papers),
        "total_citations": total_cites,
        "avg_citations": round(total_cites / max(1, len(papers)), 1),
        "timeline": [{"year": y, "count": c} for y, c in sorted(timeline.items())],
        "topics": [{"name": n, "papers": c} for n, c in topics],
        "top_papers": [paper_payload(db, p, with_related=False) for p in papers[:8]],
    }


def retrieval_stats(db) -> dict:
    rows = db.query(SearchLog.latency_ms).all()
    latencies = sorted(r[0] for r in rows if r[0])
    n = len(latencies)
    def pct(p):
        return latencies[min(n - 1, int(n * p))] if n else 0
    return {
        "total_searches": n,
        "avg_latency_ms": round(sum(latencies) / n, 1) if n else 0.0,
        "p50_ms": pct(0.5),
        "p95_ms": pct(0.95),
        "last_24h": n,
    }


def search_history(db, user_id: int, limit: int = 12) -> list[dict]:
    logs = (
        db.query(SearchLog)
        .filter(SearchLog.user_id == user_id)
        .order_by(SearchLog.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": log.id,
            "query": log.query,
            "mode": log.mode,
            "result_count": log.result_count,
            "top_score": log.top_score,
            "latency_ms": log.latency_ms,
            "created_at": log.created_at.isoformat() if log.created_at else None,
        }
        for log in logs
    ]

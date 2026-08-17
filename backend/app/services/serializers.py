"""Shared response serializers so routers and services render papers,
authors and journals identically."""
from app.models.library import Author, Journal, Paper, PaperAuthor, Topic
from app.services.nlp import cue_sentences, split_sentences

_CONTRIB_CUES = [
    "we propose",
    "we introduce",
    "we present",
    "we design",
    "contribution",
    "state-of-the-art",
    "achieve",
    "outperform",
    "we develop",
    "we demonstrate",
    "novel",
]


def make_summary(paper: Paper, max_chars: int = 420) -> str:
    sentences = split_sentences(paper.abstract)
    if not sentences:
        return paper.title[:max_chars]
    text = " ".join(sentences[:2])
    return text[:max_chars]


def paper_payload(db, paper: Paper, score: float | None = None, with_related: bool = True) -> dict:
    author_rows = (
        db.query(Author, PaperAuthor.position)
        .join(PaperAuthor, PaperAuthor.author_id == Author.id)
        .filter(PaperAuthor.paper_id == paper.id)
        .order_by(PaperAuthor.position)
        .all()
    )
    authors = [
        {"id": a.id, "name": a.name, "affiliation": a.affiliation, "position": pos}
        for a, pos in author_rows
    ]
    journal = db.get(Journal, paper.journal_id) if paper.journal_id else None
    topic = db.get(Topic, paper.topic_id) if paper.topic_id else None
    payload = {
        "id": paper.id,
        "title": paper.title,
        "abstract": paper.abstract,
        "doi": paper.doi,
        "year": paper.year,
        "language": paper.language,
        "keywords": paper.keywords or [],
        "venue_type": paper.venue_type,
        "conference": paper.conference,
        "volume": paper.volume,
        "pages": paper.pages,
        "citation_count": paper.citation_count,
        "reference_count": paper.reference_count,
        "download_count": paper.download_count,
        "authors": authors,
        "journal": journal.name if journal else None,
        "journal_id": paper.journal_id,
        "topic": topic.name if topic else None,
        "topic_id": paper.topic_id,
        "summary": make_summary(paper),
        "key_contributions": [
            s[:280] for s in cue_sentences(paper.abstract, _CONTRIB_CUES)
        ][:3],
        "chunk_count": paper.chunk_count,
        "embedding_status": paper.embedding_status,
        "source": paper.source,
        "created_at": paper.created_at.isoformat() if paper.created_at else None,
    }
    if score is not None:
        payload["similarity"] = round(score, 4)
    if with_related:
        related = (
            db.query(Paper.id)
            .filter(Paper.topic_id == paper.topic_id, Paper.id != paper.id)
            .order_by(Paper.citation_count.desc())
            .limit(3)
            .all()
        )
        payload["related_papers"] = [r[0] for r in related]
    return payload


def author_payload(db, author: Author) -> dict:
    pub_count = (
        db.query(PaperAuthor).filter(PaperAuthor.author_id == author.id).count()
    )
    return {
        **author.public(),
        "publication_count": pub_count,
    }

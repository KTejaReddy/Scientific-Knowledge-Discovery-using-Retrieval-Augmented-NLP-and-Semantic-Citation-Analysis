"""Paper comparison: structured extraction per paper + embedding similarity
matrix. Extraction is cue-phrase driven over the abstract, so it works offline
on the seeded corpus and on uploaded PDFs alike.
"""
import numpy as np

from app.models.library import Author, Journal, Paper, PaperAuthor, Topic
from app.seed.vocab import DATASETS
from app.services.embeddings import get_engine
from app.services.nlp import cue_sentences, split_sentences

_CUE_OBJECTIVES = []
_CUE_METHOD = ["we propose", "we introduce", "we present", "method", "approach", "architecture",
               "framework", "algorithm", "model", "system", "pipeline", "we design"]
_CUE_RESULTS = ["result", "achieve", "accuracy", "f1", "bleu", "improve", "outperform",
                "performance", "state-of-the-art", "reduces", "gains"]
_CUE_ADVANTAGES = ["advantage", "outperform", "superior", "robust", "efficient", "scalable",
                   "simple", "effective", "lightweight", "faster"]
_CUE_LIMITATIONS = ["limitation", "however", "cannot", "does not", "fails", "expensive",
                    "challenging", "still", "constrained", "shortcoming"]
_CUE_FUTURE = ["future work", "future research", "future direction", "open problem", "next step",
               "further", "extension", "remain", "promising direction"]


def _paper_summary(db, paper: Paper) -> dict:
    sentences = split_sentences(paper.abstract)
    author_rows = (
        db.query(Author)
        .join(PaperAuthor, PaperAuthor.author_id == Author.id)
        .filter(PaperAuthor.paper_id == paper.id)
        .order_by(PaperAuthor.position)
        .all()
    )
    topic = db.get(Topic, paper.topic_id) if paper.topic_id else None
    journal = db.get(Journal, paper.journal_id) if paper.journal_id else None
    text = f"{paper.title} {paper.abstract}".lower()
    datasets = [d for d in DATASETS if d in text]

    def cut(items, n=2):
        return [s[:260] for s in items][:n]

    return {
        "id": paper.id,
        "title": paper.title,
        "year": paper.year,
        "citations": paper.citation_count,
        "authors": [a.name for a in author_rows],
        "topic": topic.name if topic else None,
        "journal": journal.name if journal else None,
        "objectives": cut(sentences[:2]),
        "methodology": cut(cue_sentences(paper.abstract, _CUE_METHOD), 3),
        "datasets": datasets,
        "results": cut(cue_sentences(paper.abstract, _CUE_RESULTS), 3),
        "advantages": cut(cue_sentences(paper.abstract, _CUE_ADVANTAGES), 3),
        "limitations": cut(cue_sentences(paper.abstract, _CUE_LIMITATIONS), 3),
        "future_work": cut(cue_sentences(paper.abstract, _CUE_FUTURE), 2),
    }


def compare_papers(db, paper_ids: list[int]) -> dict:
    papers = []
    valid_ids = []
    for pid in paper_ids:
        p = db.get(Paper, pid)
        if p is not None:
            papers.append(_paper_summary(db, p))
            valid_ids.append(pid)

    matrix: list[list[float]] = []
    if valid_ids:
        engine = get_engine()
        texts = []
        paper_objs = {p.id: p for p in db.query(Paper).filter(Paper.id.in_(valid_ids)).all()}
        for pid in valid_ids:
            p = paper_objs.get(pid)
            texts.append(f"{p.title} {p.abstract}" if p else "")
        vecs = engine.embed(texts)
        norm = vecs / np.maximum(np.linalg.norm(vecs, axis=1, keepdims=True), 1e-9)
        matrix = [[round(float(norm[i] @ norm[j]), 4) for j in range(len(norm))] for i in range(len(norm))]

    return {
        "papers": papers,
        "matrix": matrix,
        "fields": ["objectives", "methodology", "datasets", "results", "advantages", "limitations", "future_work"],
        "count": len(papers),
    }

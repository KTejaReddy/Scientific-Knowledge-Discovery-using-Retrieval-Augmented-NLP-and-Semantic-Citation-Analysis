"""Topic discovery and evolution.

Primary topic assignments come from the curated topic taxonomy (seeded), while
:func:`run_topic_model` runs unsupervised discovery over the corpus using
BERTopic (if installed) → sklearn LDA → KMeans fallback, so the pipeline
matches the requested stack while degrading gracefully.
"""
from collections import defaultdict

from sqlalchemy import func

from app.models.library import Paper, Topic


def topic_overview(db) -> list[dict]:
    topics = db.query(Topic).order_by(Topic.paper_count.desc()).all()
    out = []
    for t in topics:
        reps = (
            db.query(Paper)
            .filter(Paper.topic_id == t.id)
            .order_by(Paper.citation_count.desc())
            .limit(3)
            .all()
        )
        out.append(
            {
                **t.public(),
                "representative_papers": [
                    {"id": p.id, "title": p.title, "year": p.year, "citations": p.citation_count}
                    for p in reps
                ],
            }
        )
    return out


def topic_evolution(db, topic_id: int | None = None) -> list[dict]:
    q = (
        db.query(Paper.year, Paper.topic_id, func.count(Paper.id))
        .group_by(Paper.year, Paper.topic_id)
        .all()
    )
    by_year: dict[int, dict[int, int]] = defaultdict(dict)
    for year, tid, count in q:
        by_year[year][tid] = count
    topics = {t.id: t.name for t in db.query(Topic).all()}
    return [
        {
            "year": year,
            "counts": {topics.get(tid, str(tid)): c for tid, c in counts.items()},
        }
        for year, counts in sorted(by_year.items())
    ]


def run_topic_model(db, sample_size: int = 2500, n_topics: int = 12, progress=None) -> dict:
    """Unsupervised topic discovery with automatic fallback chain."""
    papers = (
        db.query(Paper)
        .order_by(Paper.citation_count.desc())
        .limit(sample_size)
        .all()
    )
    texts = [f"{p.title}. {p.abstract or ''}" for p in papers]
    ids = [p.id for p in papers]

    model_name = "kmeans"
    labels = None
    try:  # BERTopic (heavy optional)
        from bertopic import BERTopic  # type: ignore

        model = BERTopic(nr_topics=n_topics, verbose=False, calculate_probabilities=False)
        topics, _ = model.fit_transform(texts)
        labels = [-1 if t == -1 else t for t in topics]
        model_name = "bertopic"
    except Exception:
        pass

    if labels is None:
        from sklearn.cluster import KMeans
        from sklearn.feature_extraction.text import TfidfVectorizer

        vec = TfidfVectorizer(max_features=8000, stop_words="english", min_df=3, max_df=0.9, sublinear_tf=True)
        matrix = vec.fit_transform(texts)
        try:
            from sklearn.decomposition import LatentDirichletAllocation

            model = LatentDirichletAllocation(n_components=n_topics, random_state=42, max_iter=8)
            doc_topic = model.fit_transform(matrix)
            labels = [int(x.argmax()) for x in doc_topic]
            model_name = "lda"
        except Exception:
            model = KMeans(n_clusters=n_topics, random_state=42, n_init=5)
            labels = list(model.fit_predict(matrix))
            model_name = "kmeans"

    groups: dict[int, list[int]] = defaultdict(list)
    for pid, label in zip(ids, labels):
        groups[label].append(pid)

    vocab_lower = {}
    try:
        from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS  # type: ignore

        vocab_lower = {w for w in ENGLISH_STOP_WORDS}
    except Exception:
        vocab_lower = set()

    topics_out = []
    for label, pids in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        sample_papers = [db.get(Paper, pid) for pid in pids if db.get(Paper, pid) is not None]
        word_counts: dict[str, int] = defaultdict(int)
        for p in sample_papers[:400]:
            for tok in (p.title + " " + (p.abstract or "")).lower().split():
                if len(tok) > 3 and tok not in vocab_lower and tok.isalpha():
                    word_counts[tok] += 1
        keywords = [w for w, _ in sorted(word_counts.items(), key=lambda kv: -kv[1])[:8]]
        by_year: dict[int, int] = defaultdict(int)
        for p in sample_papers:
            by_year[p.year] += 1
        reps = sorted(sample_papers, key=lambda p: -p.citation_count)[:4]
        topics_out.append(
            {
                "id": int(label),
                "name": " · ".join(keywords[:4]),
                "keywords": keywords,
                "size": len(pids),
                "model": model_name,
                "representative_papers": [
                    {"id": p.id, "title": p.title, "year": p.year, "citations": p.citation_count}
                    for p in reps
                ],
                "evolution": [{"year": y, "count": c} for y, c in sorted(by_year.items())],
            }
        )

    if progress:
        progress(100, "Topic model complete")
    return {"model": model_name, "n_topics": len(topics_out), "topics": topics_out}

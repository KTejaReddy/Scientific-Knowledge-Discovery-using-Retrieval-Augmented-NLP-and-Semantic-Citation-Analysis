"""Deterministic corpus generator.

Produces a realistic research corpus: 10,000+ papers across 100 topics,
5,000+ authors, 500+ institutions, 300+ journals, 50,000+ citation edges,
chunks, summaries, contributions and TF-IDF-hashed embeddings — all seeded,
so the dataset is reproducible.

Usage:  python -m app.seed.generate            # full 10k corpus
        python -m app.seed.generate --small    # 500 papers (quick smoke test)
"""
import argparse
import sys
import time
from collections import Counter, defaultdict

import numpy as np
from sqlalchemy import func

from app.core.config import get_settings
from app.db.session import SessionLocal, engine
from app.models.analytics import SearchLog, TrendSignal
from app.models.library import (
    Author,
    Chunk,
    Citation,
    EmbeddingRecord,
    Institution,
    Journal,
    Paper,
    PaperAuthor,
    Topic,
)
from app.seed import vocab
from app.services.embeddings import get_engine
from app.services.nlp import chunk_text, cue_sentences, extract_keywords, split_sentences
from app.services.vector_store import get_vector_store
from app.db.base import Base

settings = get_settings()

CONTRIB_CUES = [
    "we propose", "we introduce", "we present", "contribution", "state-of-the-art",
    "achieve", "outperform", "we develop", "novel", "we design",
]

TOPIC_COLORS = [
    "#6366f1", "#22d3ee", "#a78bfa", "#f472b6", "#fb923c", "#4ade80", "#facc15",
    "#38bdf8", "#f87171", "#34d399", "#c084fc", "#fbbf24", "#2dd4bf", "#e879f9",
    "#60a5fa", "#f97316",
]


def _clear_corpus(db) -> None:
    for model in [SearchLog, TrendSignal, EmbeddingRecord, Chunk, Citation, PaperAuthor, Paper, Author, Topic, Journal, Institution]:
        db.query(model).delete()
    db.commit()


def _build_topics(db, rng) -> list[Topic]:
    topics = []
    for i, (area, weight, topic_list) in enumerate(vocab.AREAS):
        for j, (name, keywords) in enumerate(topic_list):
            t = Topic(
                name=name,
                area=area,
                keywords=keywords,
                color=TOPIC_COLORS[(i + j) % len(TOPIC_COLORS)],
            )
            db.add(t)
            topics.append(t)
    db.commit()
    for t in topics:
        db.refresh(t)
    return topics


def _build_journals(db, rng) -> list[Journal]:
    pool = vocab.build_journal_pool()
    journals = []
    for name in pool:
        field = "interdisciplinary"
        for area, _w, _tl in vocab.AREAS:
            if area.split()[0].lower() in name.lower() or name.lower().startswith(area.split()[0].lower()):
                field = area
                break
        j = Journal(
            name=name,
            publisher=rng.choice(["Springer", "Elsevier", "ACM", "IEEE", "Nature Portfolio", "Oxford University Press", "MIT Press", "Wiley"]),
            issn=f"{int(rng.integers(1000, 9999))}-{int(rng.integers(1000, 9999))}",
            impact_factor=round(float(rng.exponential(3.0)) + 0.5, 1),
            field=field,
        )
        db.add(j)
        journals.append(j)
    db.commit()
    for j in journals:
        db.refresh(j)
    return journals


def _build_institutions(db, rng) -> list[Institution]:
    pool = vocab.build_institution_pool()
    institutions = []
    for name, country, city in pool:
        inst = Institution(
            name=name,
            country=country,
            city=city,
            type="university" if "University" in name else "institute",
            founded_year=int(rng.integers(1800, 2010)),
            website=f"https://{name.lower().replace(' ', '').replace(',', '')[:40]}.edu",
            description=f"{name} is a leading {country.lower()} institution advancing research in {', '.join(a for a, _, _ in vocab.AREAS[:6])}.",
        )
        db.add(inst)
        institutions.append(inst)
    db.commit()
    for inst in institutions:
        db.refresh(inst)
    return institutions


def _build_authors(db, rng, institutions, topics, count: int = 5000) -> list[Author]:
    names: list[str] = []
    seen: set[str] = set()
    initials = [f"{n[0]}." for n in vocab.FIRST_NAMES]
    suffixes = ["", " Jr.", " II", " III"]
    combos = []
    for first, last in zip(
        rng.choice(vocab.FIRST_NAMES, size=count, replace=True),
        rng.choice(vocab.LAST_NAMES, size=count, replace=True),
    ):
        combos.append((first, last))
    for first, last in combos:
        variant = rng.integers(0, 4)
        if variant == 0:
            name = f"{first} {last}"
        elif variant == 1:
            name = f"{first} {rng.choice(initials)} {last}"
        elif variant == 2:
            name = f"{first} {last}{rng.choice(suffixes[1:])}"
        else:
            name = f"{first}-{rng.choice(vocab.FIRST_NAMES)} {last}"
        if name not in seen:
            seen.add(name)
            names.append(name)
        if len(names) >= count:
            break
    while len(names) < count:  # safety valve
        n = f"{rng.choice(vocab.FIRST_NAMES)} {rng.choice(vocab.LAST_NAMES)} {len(names)}"
        if n not in seen:
            seen.add(n)
            names.append(n)

    authors = []
    for name in names:
        inst = institutions[int(rng.integers(0, len(institutions)))]
        area_topic = topics[int(rng.integers(0, len(topics)))]
        areas = list({area_topic.name, topics[int(rng.integers(0, len(topics)))].name})
        a = Author(
            name=name,
            affiliation=inst.name,
            institution_id=inst.id,
            orcid=f"{rng.choice(vocab.ORCID_PREFIXES)}-{rng.integers(1000, 9999)}-{rng.integers(1000, 9999)}",
            research_areas=areas,
        )
        db.add(a)
        authors.append(a)
    db.commit()
    for a in authors:
        db.refresh(a)
    return authors


def _make_abstract(rng, topic, methods, datasets, area) -> str:
    kw = topic.keywords
    k1, k2 = rng.choice(kw), rng.choice(kw)
    m1, m2 = rng.choice(methods), rng.choice(methods)
    d1, d2 = rng.choice(datasets), rng.choice(datasets)
    approach = rng.choice(vocab.APPROACHES)
    sent = []
    sent.append(rng.choice(vocab.MOTIVATION_POOL).format(area=area, kw=k1, challenge=rng.choice(vocab.CHALLENGES)))
    sent.append(rng.choice(vocab.METHOD_POOL).format(a=approach, method=m1, kw=k2, benefit=rng.choice(vocab.BENEFITS), m1=m1, m2=m2))
    sent.append(rng.choice(vocab.EVAL_POOL).format(d1=d1, d2=d2))
    sent.append(rng.choice(vocab.RESULT_POOL).format(
        metric=rng.choice(vocab.METRICS), x=int(rng.integers(1, 20)),
        cost=rng.choice(["latency", "parameters", "computation"]), v=round(float(rng.uniform(0.72, 0.99)), 3), d1=d1,
    ))
    sent.append(rng.choice(vocab.CONCLUSION_POOL).format(implication=rng.choice(vocab.IMPLICATIONS), future=rng.choice(vocab.FUTURES), kw=k2))
    return " ".join(sent)


def _make_title(rng, topic, area) -> str:
    kw = rng.choice(topic.keywords)
    return rng.choice(vocab.TITLE_PATTERNS).format(
        kw=kw.title(),
        approach=rng.choice(vocab.APPROACHES),
        target=rng.choice(vocab.TARGETS),
        claim=rng.choice(vocab.CLAIMS),
    ).rstrip(".")


def generate(papers_count: int = 10000, fresh: bool = True, seed: int = 42, verbose: bool = True) -> None:
    t0 = time.time()
    rng = np.random.default_rng(seed)
    db = SessionLocal()
    try:
        if fresh:
            _clear_corpus(db)
        if verbose:
            print("Building taxonomy…")

        topics = _build_topics(db, rng)
        journals = _build_journals(db, rng)
        institutions = _build_institutions(db, rng)
        authors = _build_authors(db, rng, institutions, topics)
        # Note: _build_journals / _build_institutions take `rng` for determinism.

        topic_ids = [t.id for t in topics]
        journal_ids = [j.id for j in journals]
        area_weights = np.array([w for _a, w, _tl in vocab.AREAS], dtype=float)
        area_weights = area_weights / area_weights.sum()
        area_index = {a: i for i, (a, _w, _tl) in enumerate(vocab.AREAS)}
        flat_topics = vocab.TOPICS_FLAT

        if verbose:
            print(f"Generating {papers_count} papers…")

        papers: list[Paper] = []
        year_weights = np.linspace(0.35, 1.0, 12)  # 2015..2026, weighted recent
        year_weights = year_weights / year_weights.sum()
        for i in range(papers_count):
            area_i = int(rng.choice(len(area_weights), p=area_weights))
            area, _w, topic_list = vocab.AREAS[area_i]
            topic = topic_list[int(rng.integers(0, len(topic_list)))]
            topic_obj = topics[flat_topics.index((topic[0], topic[1]))]
            methods = [m for m in vocab.METHODS if any(k in m for k in topic[1])] or vocab.METHODS[:12]
            datasets = [d for d in vocab.DATASETS if d in area.lower()] or vocab.DATASETS[:14]
            year = int(2015 + rng.choice(12, p=year_weights))
            abstract = _make_abstract(rng, topic_obj, methods, datasets, area)
            venue_type = str(rng.choice(["journal", "journal", "journal", "conference", "conference", "preprint"]))
            conference = str(rng.choice(vocab.CONFERENCES)) if venue_type == "conference" else ""
            # numpy ints break SQLite FK matching — always cast to Python int
            journal_id = int(rng.choice(journal_ids)) if venue_type == "journal" else None
            keywords = list({rng.choice(topic[1]), rng.choice(topic[1]), rng.choice(methods), rng.choice(vocab.CONCEPTS)})
            title = _make_title(rng, topic_obj, area)
            p = Paper(
                title=title,
                abstract=abstract,
                doi=f"10.{rng.integers(1000, 9999)}/scilens.{rng.integers(10000, 99999)}.{i}",
                year=year,
                keywords=keywords,
                venue_type=venue_type,
                journal_id=journal_id,
                conference=conference,
                volume=str(rng.integers(1, 120)),
                pages=f"{rng.integers(1, 999)}–{rng.integers(1000, 1999)}",
                reference_count=int(rng.integers(0, 60)),
                download_count=int(rng.integers(0, 2000)),
                topic_id=topic_obj.id,
                source="seed",
                language="en",
            )
            db.add(p)
            papers.append(p)
            if (i + 1) % 2500 == 0:
                db.commit()
                if verbose:
                    print(f"  {i + 1}/{papers_count} papers")
        db.commit()
        for p in papers:
            db.refresh(p)

        # ------------------------------------------------------------------ #
        # Summaries + contributions + chunks
        # ------------------------------------------------------------------ #
        if verbose:
            print("Writing summaries, contributions and chunks…")
        for i, p in enumerate(papers):
            sentences = split_sentences(p.abstract)
            if sentences:
                p.summary = " ".join(sentences[:2])[:420]
            p.key_contributions = [s[:280] for s in cue_sentences(p.abstract, CONTRIB_CUES)][:3] or [p.title[:200]]
            text = f"{p.title}. {p.abstract}"
            chunks = chunk_text(text, max_chars=1100)
            for ci, c in enumerate(chunks[:4]):
                db.add(Chunk(paper_id=p.id, idx=ci, text=c, tokens=len(c.split())))
            p.chunk_count = min(4, len(chunks))
            if (i + 1) % 2500 == 0:
                db.commit()
        db.commit()

        # ------------------------------------------------------------------ #
        # Citations (references earlier-or-same-year papers)
        # ------------------------------------------------------------------ #
        if verbose:
            print("Building citation network…")
        by_year: dict[int, list[int]] = defaultdict(list)
        for p in papers:
            by_year[p.year].append(p.id)
        years_sorted = sorted(by_year)
        citation_rows = []
        ref_counts = [0] * len(papers)
        for i, p in enumerate(papers):
            eligible = []
            for y in years_sorted:
                if y > p.year:
                    break
                eligible.extend(by_year[y])
            if not eligible:
                continue
            n_refs = int(rng.poisson(5.0)) + 1
            n_refs = min(n_refs, len(eligible))
            refs = rng.choice(eligible, size=n_refs, replace=False)
            for rid in refs:
                if rid == p.id:
                    continue
                citation_rows.append((p.id, int(rid)))
                ref_counts[i] += 1
            if len(citation_rows) >= 55000:
                break
        for src, dst in citation_rows:
            db.add(Citation(paper_id=src, cited_paper_id=dst, intent=rng.choice(["background", "method", "compare", "extend"])))
        db.commit()

        # citation counts (incoming)
        in_counts: Counter = Counter(dst for _src, dst in citation_rows)
        for p in papers:
            p.citation_count = in_counts.get(p.id, 0)
        db.commit()

        # h-index per author
        if verbose:
            print("Computing author metrics…")
        author_pubs: dict[int, list[int]] = defaultdict(list)
        n_authors = len(authors)
        for i, p in enumerate(papers):
            k = int(rng.integers(1, 7))
            chosen = rng.choice(n_authors, size=min(k, n_authors), replace=False)
            for pos, aidx in enumerate(chosen):
                db.add(PaperAuthor(paper_id=p.id, author_id=authors[aidx].id, position=pos))
                author_pubs[authors[aidx].id].append(p.citation_count)
        db.commit()
        for a in authors:
            cites = sorted(author_pubs.get(a.id, []), reverse=True)
            h = 0
            for c in cites:
                if c > h:
                    h += 1
                else:
                    break
            a.h_index = h
            a.citation_count = sum(cites)
        db.commit()

        # ------------------------------------------------------------------ #
        # Topic aggregates + trend signals
        # ------------------------------------------------------------------ #
        if verbose:
            print("Computing topic and trend aggregates…")
        for t in topics:
            tp = db.query(Paper).filter(Paper.topic_id == t.id).all()
            t.paper_count = len(tp)
            if tp:
                t.avg_year = round(sum(p.year for p in tp) / len(tp), 1)
            t.growth_rate = round(0.0, 3)
        db.commit()
        years_now = list(range(2015, 2027))
        for t in topics:
            series = [db.query(Paper).filter(Paper.topic_id == t.id, Paper.year == y).count() for y in years_now]
            recent = sum(series[-2:])
            prior = sum(series[-5:-2])
            t.growth_rate = round((recent - prior) / max(1, prior), 3)
            t.is_emerging = recent >= 5 and (recent - prior) / max(1, prior) > 0.4
        db.commit()
        for t in topics:
            for y in years_now:
                count = db.query(Paper).filter(Paper.topic_id == t.id, Paper.year == y).count()
                if count:
                    db.add(TrendSignal(topic_id=t.id, year=y, paper_count=count, citation_count=count * 3))
        db.commit()

        # ------------------------------------------------------------------ #
        # Embeddings
        # ------------------------------------------------------------------ #
        if verbose:
            print("Generating embeddings (may take a moment)…")
        engine_ = get_engine()
        texts = [f"{p.title}. {p.abstract or ''}" for p in papers]
        ids = [p.id for p in papers]
        store = get_vector_store()
        store.rebuild(ids, texts)
        for pid in ids:
            db.add(EmbeddingRecord(paper_id=pid, model=engine_.backend, dim=engine_.dim, status="done"))
        db.commit()
        for p in papers:
            p.embedding_status = "done"
        db.commit()

        # ------------------------------------------------------------------ #
        # Search history sample
        # ------------------------------------------------------------------ #
        if verbose:
            print("Seeding search history…")
        sample_queries = [
            "transformer language model", "attention mechanism", "image segmentation",
            "reinforcement learning control", "knowledge graph embedding", "federated learning privacy",
            "question answering squad", "text summarization", "adversarial robustness",
            "drug discovery molecular", "speech recognition", "recommender system",
        ]
        for i in range(200):
            db.add(
                SearchLog(
                    user_id=None,
                    query=f"{rng.choice(sample_queries)} {rng.integers(0, 5) if rng.random() < 0.2 else ''}".strip(),
                    mode="hybrid",
                    result_count=int(rng.integers(20, 400)),
                    top_score=round(float(rng.uniform(0.5, 0.95)), 3),
                    latency_ms=int(rng.integers(12, 220)),
                )
            )
        db.commit()

        elapsed = time.time() - t0
        if verbose:
            print(
                f"\n[OK] Corpus generated in {elapsed:.1f}s — {len(papers)} papers, "
                f"{len(authors)} authors, {len(institutions)} institutions, "
                f"{len(journals)} journals, {len(citation_rows)} citations, "
                f"{len(ids)} embeddings ({engine_.backend}, dim {engine_.dim})."
            )
    finally:
        db.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed the SciLens corpus")
    parser.add_argument("--small", action="store_true", help="Generate 500 papers for a quick smoke test")
    parser.add_argument("--papers", type=int, default=None, help="Explicit paper count")
    parser.add_argument("--keep", action="store_true", help="Append to existing corpus instead of clearing")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    count = args.papers or (500 if args.small else 10000)
    if args.keep:
        Base.metadata.create_all(engine)
    else:
        # Fresh seed: rebuild the schema to avoid drift between runs.
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
    generate(papers_count=count, fresh=not args.keep, seed=args.seed)


if __name__ == "__main__":
    sys.exit(main())

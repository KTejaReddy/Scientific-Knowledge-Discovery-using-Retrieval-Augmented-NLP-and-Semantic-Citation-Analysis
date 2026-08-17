"""Research trend analysis: publication/citation growth, emerging topics,
keyword popularity and simple regression-based forecasting."""
from collections import defaultdict

import numpy as np
from sqlalchemy import func

from app.models.library import Paper, Topic
from app.services.nlp import is_stopword, tokenize

_RECENT_YEARS = [y for y in range(2024, 2027)]


def publication_trends(db) -> dict:
    paper_rows = (
        db.query(Paper.year, func.count(Paper.id)).group_by(Paper.year).all()
    )
    cit_rows = (
        db.query(Paper.year, func.sum(Paper.citation_count)).group_by(Paper.year).all()
    )
    by_year = {y: 0 for y in range(2012, 2030)}
    for y, c in paper_rows:
        by_year[y] = c
    citation_year = {y: 0 for y in range(2012, 2030)}
    for y, c in cit_rows:
        citation_year[y] = int(c or 0)

    # venue split
    venue_rows = db.query(Paper.year, Paper.venue_type, func.count(Paper.id)).group_by(Paper.year, Paper.venue_type).all()
    venues: dict[str, dict[int, int]] = defaultdict(lambda: defaultdict(int))
    for y, vt, c in venue_rows:
        venues[vt][y] = c

    # top topic series
    top_topics = (
        db.query(Topic.id, Topic.name, Topic.paper_count)
        .order_by(Topic.paper_count.desc())
        .limit(8)
        .all()
    )
    topic_rows = (
        db.query(Paper.topic_id, Paper.year, func.count(Paper.id))
        .group_by(Paper.topic_id, Paper.year)
        .all()
    )
    topic_series = {t.id: {"name": t.name, "data": {}} for t in top_topics}
    for tid, y, c in topic_rows:
        if tid in topic_series:
            topic_series[tid]["data"][y] = c

    return {
        "papers_per_year": [{"year": y, "count": c} for y, c in sorted(by_year.items())],
        "citations_per_year": [{"year": y, "count": c} for y, c in sorted(citation_year.items())],
        "venues": [
            {"venue": vt, "data": [{"year": y, "count": d[y]} for y in sorted(d) if y >= 2015]}
            for vt, d in venues.items()
        ],
        "topics": [
            {"topic_id": t.id, "name": t.name, "data": [{"year": y, "count": d.get(y, 0)} for y in range(2015, 2027)]}
            for t in top_topics
            for d in [topic_series[t.id]["data"]]
        ],
    }


def emerging_topics(db, recent: int = 2, prior: int = 3) -> list[dict]:
    now = 2026
    topics = db.query(Topic).all()
    rows = (
        db.query(Paper.topic_id, Paper.year, func.count(Paper.id))
        .group_by(Paper.topic_id, Paper.year)
        .all()
    )
    counts: dict[int, dict[int, int]] = defaultdict(lambda: defaultdict(int))
    for tid, y, c in rows:
        counts[tid][y] = c
    out = []
    for t in topics:
        series = counts.get(t.id, {})
        recent_total = sum(series.get(now - i, 0) for i in range(recent))
        prior_total = sum(series.get(now - recent - i, 0) for i in range(prior))
        base = max(1, prior_total)
        growth = (recent_total - prior_total) / base
        total = sum(series.values())
        out.append(
            {
                "topic_id": t.id,
                "name": t.name,
                "color": t.color,
                "recent_papers": recent_total,
                "prior_papers": prior_total,
                "growth_rate": round(growth, 3),
                "total_papers": total,
                "is_emerging": recent_total >= 5 and growth > 0.4,
                "is_declining": prior_total >= 5 and growth < -0.3,
            }
        )
    out.sort(key=lambda x: -x["growth_rate"])
    return out


def keyword_trends(db, top_k: int = 12) -> list[dict]:
    papers = db.query(Paper.year, Paper.title, Paper.keywords).filter(Paper.year >= 2016).all()
    yearly: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for year, title, keywords in papers:
        toks = set(tokenize(title))
        for kw in keywords or []:
            toks.add(kw.lower().replace(" ", "_"))
        for tok in toks:
            if tok in ("_",) or len(tok) < 4 or is_stopword(tok.replace("_", " ")):
                continue
            yearly[year][tok] += 1
    trend: dict[str, dict[int, int]] = defaultdict(lambda: defaultdict(int))
    for year, counts in yearly.items():
        for tok, c in counts.items():
            trend[tok][year] += c
    top_keywords = sorted(trend.keys(), key=lambda k: -sum(trend[k].values()))[:top_k]
    return [
        {"keyword": kw, "data": [{"year": y, "count": trend[kw].get(y, 0)} for y in sorted(yearly)]}
        for kw in top_keywords
    ]


def forecast(db, horizon: int = 5, top_n: int = 12) -> list[dict]:
    """Linear-regression extrapolation of topic publication counts."""
    topics = (
        db.query(Topic)
        .order_by(Topic.paper_count.desc())
        .limit(top_n)
        .all()
    )
    rows = (
        db.query(Paper.topic_id, Paper.year, func.count(Paper.id))
        .group_by(Paper.topic_id, Paper.year)
        .all()
    )
    counts: dict[int, dict[int, int]] = defaultdict(lambda: defaultdict(int))
    for tid, y, c in rows:
        counts[tid][y] = c
    out = []
    for t in topics:
        series = counts.get(t.id, {})
        years = sorted(series)
        if len(years) < 3:
            continue
        x = np.array(years, dtype=float)
        y = np.array([series[yy] for yy in years], dtype=float)
        slope, intercept = np.polyfit(x, y, 1)
        history = [{"year": yy, "count": series[yy]} for yy in years]
        future = [
            {"year": years[-1] + i + 1, "count": max(0, int(slope * (years[-1] + i + 1) + intercept))}
            for i in range(horizon)
        ]
        out.append(
            {
                "topic_id": t.id,
                "name": t.name,
                "color": t.color,
                "slope": round(float(slope), 2),
                "history": history,
                "forecast": future,
            }
        )
    out.sort(key=lambda x: -x["slope"])
    return out

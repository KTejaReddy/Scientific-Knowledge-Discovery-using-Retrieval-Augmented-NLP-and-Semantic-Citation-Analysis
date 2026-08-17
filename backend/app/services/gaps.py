"""Research gap detection.

Three signal families are mined from the corpus:

* **under-explored** — method × dataset combinations that never co-occur;
* **missing_comparison** — combinations where both sides are individually
  popular but have never been studied together (no head-to-head evidence);
* **open_challenge** — hot, fast-growing topics with thin citation density.

Results are persisted to the ``research_gaps`` table so they can be audited.
"""
from collections import defaultdict
from datetime import datetime, timezone

from sqlalchemy import func

from app.models.analytics import ResearchGap
from app.models.library import Paper, Topic
from app.seed.vocab import DATASETS, METHODS


def _load_coverage(db):
    topics = db.query(Topic).all()
    rows = db.query(Paper.id, Paper.topic_id, Paper.title, Paper.abstract, Paper.keywords).all()
    by_topic: dict[int, list[tuple[int, str]]] = defaultdict(list)
    for pid, tid, title, abstract, keywords in rows:
        if tid is None:
            continue
        text = f"{title} {abstract or ''} {' '.join(keywords or [])}".lower()
        by_topic[tid].append((pid, text))
    return topics, by_topic


def _gaps_for_topic(t: Topic, docs: list[tuple[int, str]], cap: int = 12) -> list[dict]:
    method_docs: dict[str, set[int]] = defaultdict(set)
    dataset_docs: dict[str, set[int]] = defaultdict(set)
    for pid, text in docs:
        for m in METHODS:
            if m in text:
                method_docs[m].add(pid)
        for d in DATASETS:
            if d in text:
                dataset_docs[d].add(pid)

    gaps = []
    for m, mpapers in method_docs.items():
        for d, dpapers in dataset_docs.items():
            if not (mpapers & dpapers):
                total = len(mpapers) + len(dpapers)
                if len(mpapers) >= 4 and len(dpapers) >= 4:
                    kind, severity = "missing_comparison", "high" if t.is_emerging else "medium"
                else:
                    kind, severity = "under_explored", "low" if total < 6 else "medium"
                gaps.append(
                    {
                        "kind": kind,
                        "severity": severity,
                        "method": m,
                        "dataset": d,
                        "method_count": len(mpapers),
                        "dataset_count": len(dpapers),
                        "evidence_count": len(mpapers) + len(dpapers),
                        "title": f"{m.replace('-', ' ').title()} has never been evaluated on {d.replace('-', ' ').title()} in {t.name}",
                    }
                )
                if len(gaps) >= cap:
                    return gaps
    return gaps


def detect_gaps(db, progress=None) -> dict:
    topics, by_topic = _load_coverage(db)

    # Open challenges: fast-growing topics with low citation density.
    avg_rows = (
        db.query(Paper.topic_id, func.avg(Paper.citation_count), func.count(Paper.id))
        .group_by(Paper.topic_id)
        .all()
    )
    avg_cites = {tid: float(avg) for tid, avg, _ in avg_rows}
    counts = {tid: int(c) for tid, _, c in avg_rows}

    all_gaps: list[dict] = []
    for i, t in enumerate(topics):
        docs = by_topic.get(t.id, [])
        if not docs:
            continue
        for gap in _gaps_for_topic(t, docs):
            gap.update(
                {
                    "topic_id": t.id,
                    "topic_name": t.name,
                    "topic_emerging": t.is_emerging,
                }
            )
            all_gaps.append(gap)
        # open challenge signal
        if t.is_emerging and counts.get(t.id, 0) >= 8 and avg_cites.get(t.id, 0) < 3:
            all_gaps.append(
                {
                    "kind": "open_challenge",
                    "severity": "high",
                    "method": "",
                    "dataset": "",
                    "method_count": 0,
                    "dataset_count": 0,
                    "evidence_count": counts.get(t.id, 0),
                    "topic_id": t.id,
                    "topic_name": t.name,
                    "topic_emerging": True,
                    "title": f"{t.name} is growing fast but papers receive very few citations — open problems are likely unresolved",
                    "description": (
                        f"Despite {counts.get(t.id, 0)} recent papers averaging only "
                        f"{avg_cites.get(t.id, 0):.1f} citations each, this area is expanding. "
                        "High growth + low citation density usually signals unsolved core problems "
                        "and fragmented evaluation standards."
                    ),
                }
            )
        if progress:
            progress(int(30 + 60 * i / max(1, len(topics))), f"Scanning topic {i + 1}/{len(topics)}")

    # Rank: severity order, then evidence.
    order = {"high": 0, "medium": 1, "low": 2}
    all_gaps.sort(key=lambda g: (order.get(g["severity"], 3), -g["evidence_count"]))
    selected = all_gaps[:80]

    for g in selected:
        if g["method"] and g["dataset"]:
            g["opportunities"] = [
                f"Conduct the first study applying {g['method'].replace('-', ' ').title()} to {g['dataset'].replace('-', ' ').title()} in the context of {g['topic_name']}.",
                f"Benchmark existing {g['topic_name']} methods on {g['dataset'].replace('-', ' ').title()} and publish a comparison baseline.",
                f"Build a hybrid {g['method'].replace('-', ' ').title()} pipeline targeting the {g['topic_name']} use case and evaluate on {g['dataset'].replace('-', ' ').title()}.",
            ]
        else:
            g["opportunities"] = [
                f"Write a systematic review of {g['topic_name']} to consolidate scattered evaluation protocols.",
                f"Propose a shared benchmark and baseline suite for {g['topic_name']}.",
            ]
        g["description"] = g.get("description") or (
            f"{g['method_count']} papers use the method and {g['dataset_count']} papers use the "
            f"dataset in this topic, but no paper combines them — a credible, low-competition slot "
            f"for novel contribution."
        )

    # Persist
    db.query(ResearchGap).delete()
    for g in selected:
        db.add(
            ResearchGap(
                topic_id=g.get("topic_id"),
                topic_name=g.get("topic_name", ""),
                title=g["title"],
                description=g.get("description", ""),
                kind=g["kind"],
                evidence=g.get("opportunities", []),
                evidence_count=g.get("evidence_count", 0),
                severity=g["severity"],
                opportunities=g.get("opportunities", []),
            )
        )
    db.commit()

    summary = {
        "total": len(selected),
        "by_kind": {
            kind: sum(1 for g in selected if g["kind"] == kind)
            for kind in ("under_explored", "missing_comparison", "open_challenge")
        },
        "by_severity": {
            sev: sum(1 for g in selected if g["severity"] == sev)
            for sev in ("high", "medium", "low")
        },
    }
    if progress:
        progress(100, "Gap analysis complete")
    return {
        "gaps": selected,
        "summary": summary,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


def gaps_for_topics(db, topic_ids: list[int], cap: int = 8) -> list[dict]:
    """Lightweight gap scan limited to specific topics (used by reviews)."""
    topics, by_topic = _load_coverage(db)
    out = []
    for t in topics:
        if t.id not in topic_ids:
            continue
        for gap in _gaps_for_topic(t, by_topic.get(t.id, []), cap=3):
            gap.update({"topic_id": t.id, "topic_name": t.name})
            out.append(gap)
    return out[:cap]


def gap_report_markdown(db) -> str:
    gaps = db.query(ResearchGap).order_by(ResearchGap.severity).all()
    lines = ["# Research Gap Analysis Report", ""]
    lines.append(f"Generated by SciLens · {len(gaps)} gaps detected", "")
    lines.append("## Summary", "")
    lines.append("| Severity | Count |", "| --- | --- |")
    for sev in ("high", "medium", "low"):
        lines.append(f"| {sev.title()} | {sum(1 for g in gaps if g.severity == sev)} |")
    lines.append("", "## Detected Gaps", "")
    for i, g in enumerate(gaps, 1):
        lines.append(f"### {i}. [{g.severity.upper()}] {g.title}")
        lines.append(g.description)
        lines.append("")
        if g.opportunities:
            lines.append("**Suggested directions:**")
            for o in g.opportunities:
                lines.append(f"- {o}")
            lines.append("")
    return "\n".join(lines)

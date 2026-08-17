"""AI literature review generator.

Builds a structured review (introduction → related work → methodologies →
comparative analysis → strengths → limitations → research gaps → future scope
→ references) from retrieved papers, gap signals and cue-phrase mining.
Exports to Markdown, DOCX (python-docx) and PDF (reportlab).
"""
from collections import Counter, defaultdict
from io import BytesIO

from app.models.library import Paper
from app.models.workspace import Review
from app.seed.vocab import DATASETS, METHODS
from app.services.gaps import gaps_for_topics
from app.services.nlp import cue_sentences
from app.services.retrieval import semantic_search


def _count_concepts(papers: list[dict]) -> tuple[Counter, Counter]:
    methods: Counter = Counter()
    datasets: Counter = Counter()
    for p in papers:
        text = f"{p['title']} {p['abstract'] or ''} {p.get('topic') or ''}".lower()
        for m in METHODS:
            if m in text:
                methods[m.title()] += 1
        for d in DATASETS:
            if d in text:
                datasets[d.title()] += 1
    return methods, datasets


def generate_literature_review(
    db,
    user_id: int,
    scope: str,
    focus: str = "",
    n_papers: int = 20,
    progress=None,
) -> dict:
    if progress:
        progress(10, "Retrieving papers")
    search = semantic_search(db, scope, mode="hybrid", filters={}, page=1, page_size=n_papers, user_id=user_id)
    papers = search["items"]
    if not papers:
        raise ValueError("No papers found for this scope — try a broader topic.")

    if progress:
        progress(40, "Mining methodologies and datasets")
    methods, datasets = _count_concepts(papers)
    clusters: dict[str, list[dict]] = defaultdict(list)
    for p in papers:
        clusters[p.get("topic") or "General"].append(p)

    top = papers[:5]
    strengths = []
    for p in top:
        strengths += [s[:260] for s in cue_sentences(p["abstract"], ["outperform", "advantage", "robust", "efficient", "superior", "effective", "state-of-the-art"])][:2]
    limitations = []
    for p in top:
        limitations += [s[:260] for s in cue_sentences(p["abstract"], ["limitation", "however", "cannot", "does not", "fails", "challenging", "future", "still"])][:2]

    if progress:
        progress(65, "Detecting research gaps")
    topic_ids = [p.get("topic_id") for p in papers if p.get("topic_id")]
    gaps = gaps_for_topics(db, topic_ids, cap=6)

    future_scope = []
    for p in top:
        future_scope += [s[:260] for s in cue_sentences(p["abstract"], ["future work", "future research", "open problem", "next step", "further", "extension"])][:2]

    # ---- Assemble sections ------------------------------------------------- #
    years = [p["year"] for p in papers]
    sections = []

    sections.append({
        "heading": "Introduction",
        "body": (
            f"This literature review synthesizes {len(papers)} papers retrieved for the scope "
            f"**{scope}**{f' with focus on *{focus}*' if focus else ''}. The corpus spans "
            f"{min(years)}–{max(years)}, with a median citation count of "
            f"{int(sum(p['citation_count'] for p in papers) / max(1, len(papers)))} per paper. "
            "The review organizes related work into thematic clusters, compares dominant "
            "methodologies and datasets, surfaces open problems and recommends future directions."
        ),
    })

    cluster_text = []
    for name, members in sorted(clusters.items(), key=lambda kv: -len(kv[1])):
        refs = " ".join(f"[{papers.index(p) + 1}]" for p in members[:6])
        cluster_text.append(f"**{name}** ({len(members)} papers, {refs})")
    sections.append({
        "heading": "Related Work",
        "body": "The retrieved literature clusters into the following themes:\n\n" + "\n".join(f"- {t}" for t in cluster_text),
    })

    method_lines = "\n".join(f"- **{m}** — used in {c} paper(s)" for m, c in methods.most_common(10))
    dataset_lines = "\n".join(f"- **{d}** — evaluated in {c} paper(s)" for d, c in datasets.most_common(8))
    sections.append({
        "heading": "Methodologies & Benchmarks",
        "body": f"**Dominant methods:**\n{method_lines}\n\n**Common benchmarks:**\n{dataset_lines}",
    })

    table = "| # | Title | Year | Method cluster | Citations |\n|---|---|---|---|---|\n"
    for i, p in enumerate(top, 1):
        table += f"| {i} | {p['title'][:70]} | {p['year']} | {p.get('topic') or '—'} | {p['citation_count']} |\n"
    sections.append({
        "heading": "Comparative Analysis",
        "body": "The table below ranks the most influential retrieved papers.\n\n" + table,
    })

    sections.append({
        "heading": "Strengths",
        "body": "\n\n".join(f"- {s}" for s in strengths) or "No explicit strength claims were found in the top papers.",
    })
    sections.append({
        "heading": "Limitations & Weaknesses",
        "body": "\n\n".join(f"- {s}" for s in limitations) or "No explicit limitation statements were found.",
    })

    gap_lines = "\n\n".join(f"- **[{g['severity'].upper()}]** {g['title']}" for g in gaps)
    sections.append({
        "heading": "Research Gaps",
        "body": gap_lines or "No under-explored combinations detected within this scope.",
    })

    sections.append({
        "heading": "Future Scope",
        "body": "\n\n".join(f"- {s}" for s in future_scope[:6]) + "\n\n" + "\n".join(f"- {o}" for g in gaps for o in g.get("opportunities", [])[:1]),
    })

    refs = "\n\n".join(
        f"[{i}] {p['authors'][0]['name'] if p['authors'] else 'Unknown'} et al. ({p['year']}). *{p['title']}*. "
        f"{p.get('journal') or p.get('conference') or '—'} · {p['citation_count']} citations."
        for i, p in enumerate(papers, 1)
    )
    sections.append({"heading": "References", "body": refs})

    title = f"Literature Review: {scope[:100]}"
    markdown = _render_markdown(title, sections)

    review = Review(
        user_id=user_id,
        title=title,
        scope=scope,
        n_papers=len(papers),
        content={"sections": sections, "papers": [p["id"] for p in papers]},
        markdown=markdown,
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    if progress:
        progress(100, "Review generated")
    return {"id": review.id, "title": title, "sections": sections, "markdown": markdown}


def _render_markdown(title: str, sections: list[dict]) -> str:
    lines = [f"# {title}", ""]
    for sec in sections:
        lines.append(f"## {sec['heading']}")
        lines.append("")
        lines.append(sec["body"])
        lines.append("")
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
# Exporters
# --------------------------------------------------------------------------- #
def export_review(db, review_id: int, fmt: str = "markdown") -> tuple[bytes, str, str]:
    review = db.get(Review, review_id)
    if review is None:
        raise ValueError("Review not found")
    md = review.markdown or ""

    if fmt == "markdown":
        return md.encode("utf-8"), "text/markdown; charset=utf-8", f"review-{review_id}.md"

    if fmt == "docx":
        try:
            import docx  # type: ignore
            from docx.shared import Pt  # type: ignore
        except ImportError:
            raise ValueError("python-docx is not installed — install requirements-ml.txt or export Markdown instead.")
        document = docx.Document()
        for sec in review.content.get("sections", []):
            document.add_heading(sec["heading"], level=1)
            for para in sec["body"].split("\n"):
                if para.strip():
                    document.add_paragraph(para)
        buffer = BytesIO()
        document.save(buffer)
        return (
            buffer.getvalue(),
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            f"review-{review_id}.docx",
        )

    if fmt == "pdf":
        try:
            from reportlab.lib.pagesizes import A4  # type: ignore
            from reportlab.lib.styles import getSampleStyleSheet  # type: ignore
            from reportlab.lib.units import inch  # type: ignore
            from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer  # type: ignore
        except ImportError:
            raise ValueError("reportlab is not installed — install requirements-ml.txt or export Markdown instead.")
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=0.8 * inch, rightMargin=0.8 * inch)
        styles = getSampleStyleSheet()
        story = []
        story.append(Paragraph(review.title, styles["Title"]))
        story.append(Spacer(1, 12))
        for sec in review.content.get("sections", []):
            story.append(Paragraph(sec["heading"], styles["Heading1"]))
            for para in sec["body"].split("\n"):
                if para.strip():
                    story.append(Paragraph(para.replace("\n", "<br/>")[:4000], styles["BodyText"]))
        doc.build(story)
        return buffer.getvalue(), "application/pdf", f"review-{review_id}.pdf"

    raise ValueError(f"Unsupported format: {fmt}")

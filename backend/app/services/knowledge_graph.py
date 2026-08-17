"""AI-generated knowledge graph.

Typed nodes (papers, authors, institutions, topics, methods, datasets) and
typed relations (authored_by, affiliated_with, based_on, uses, evaluated_on,
extends, compared_with) are derived from the corpus: author affiliations come
from authorship records, concept mentions are matched against the domain
vocabulary in the abstract, and research relations are inferred from the
citation network.
"""
from app.models.library import Author, Citation, Institution, Paper, PaperAuthor, Topic
from app.seed.vocab import DATASETS, METHODS


def _add_node(nodes: dict, nid: str, label: str, ntype: str, **extra) -> None:
    if nid not in nodes:
        nodes[nid] = {"id": nid, "label": label, "type": ntype, **extra}


def _add_edge(edges: list, source: str, target: str, relation: str) -> None:
    edges.append({"source": source, "target": target, "relation": relation})


def build_knowledge_graph(
    db,
    paper_id: int | None = None,
    topic_id: int | None = None,
    limit: int = 80,
    max_nodes: int = 500,
    max_edges: int = 1500,
) -> dict:
    q = db.query(Paper)
    if paper_id:
        q = q.filter(Paper.id == paper_id)
    elif topic_id:
        q = q.filter(Paper.topic_id == topic_id)
    papers = q.order_by(Paper.citation_count.desc()).limit(limit).all()
    paper_ids = {p.id for p in papers}

    topic = db.get(Topic, topic_id) if topic_id else None
    if topic is not None:
        _add_node({}, "", "", "")  # placeholder removed below
    nodes: dict[str, dict] = {}
    edges: list[dict] = []

    if topic is not None:
        _add_node(nodes, f"topic{topic.id}", topic.name, "topic")

    for p in papers:
        pid = f"p{p.id}"
        _add_node(
            nodes,
            pid,
            (p.title or "")[:70],
            "paper",
            year=p.year,
            citations=p.citation_count,
        )
        author_rows = (
            db.query(Author)
            .join(PaperAuthor, PaperAuthor.author_id == Author.id)
            .filter(PaperAuthor.paper_id == p.id)
            .order_by(PaperAuthor.position)
            .all()
        )
        for a in author_rows:
            aid = f"a{a.id}"
            _add_node(nodes, aid, a.name, "author")
            _add_edge(edges, aid, pid, "authored_by")
            if a.institution_id:
                inst = db.get(Institution, a.institution_id)
                if inst:
                    iid = f"i{inst.id}"
                    _add_node(nodes, iid, inst.name[:50], "institution")
                    _add_edge(edges, aid, iid, "affiliated_with")
        if p.topic_id:
            t = db.get(Topic, p.topic_id)
            if t:
                tid = f"t{t.id}"
                _add_node(nodes, tid, t.name, "topic")
                _add_edge(edges, pid, tid, "based_on")

        text = f"{p.title} {p.abstract}".lower()
        for m in METHODS:
            if m in text:
                mid = f"m{m}"
                _add_node(nodes, mid, m.title(), "method")
                _add_edge(edges, pid, mid, "uses")
        for d in DATASETS:
            if d in text:
                did = f"d{d}"
                _add_node(nodes, did, d.title(), "dataset")
                _add_edge(edges, pid, did, "evaluated_on")

    # Citation edges among the selected papers.
    rows = (
        db.query(Citation.paper_id, Citation.cited_paper_id)
        .filter(Citation.paper_id.in_(paper_ids))
        .all()
    )
    for src, dst in rows:
        if dst in paper_ids:
            _add_edge(edges, f"p{src}", f"p{dst}", "extends")
        elif nodes.get(f"p{dst}"):
            _add_edge(edges, f"p{src}", f"p{dst}", "extends")

    # Co-citation "compared_with" edges (cap for readability).
    compared = 0
    for src, dst in rows:
        if compared >= 300:
            break
        if src in paper_ids and dst in paper_ids and src != dst:
            _add_edge(edges, f"p{src}", f"p{dst}", "compared_with")
            compared += 1

    node_list = list(nodes.values())[:max_nodes]
    node_ids = {n["id"] for n in node_list}
    edge_list = [e for e in edges if e["source"] in node_ids and e["target"] in node_ids][:max_edges]

    return {
        "nodes": node_list,
        "edges": edge_list,
        "node_types": ["paper", "author", "institution", "topic", "method", "dataset"],
        "relations": ["authored_by", "affiliated_with", "based_on", "uses", "evaluated_on", "extends", "compared_with"],
        "stats": {"nodes": len(node_list), "edges": len(edge_list), "papers": len(papers)},
    }

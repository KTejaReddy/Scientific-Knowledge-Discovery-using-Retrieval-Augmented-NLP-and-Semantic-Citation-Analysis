"""Citation network analytics built on NetworkX.

Provides influence ranking (PageRank), community detection, ego subgraphs for
the interactive explorer, shortest citation paths, co-citation and
bibliographic coupling — the classic bibliometric measures, computed live
over the stored citation edges.
"""
import networkx as nx

from app.models.library import Citation, Paper, Topic


class CitationGraph:
    def __init__(self, db) -> None:
        self.graph = nx.DiGraph()
        self.topics: dict[int, str] = {}
        self._build(db)

    # ------------------------------------------------------------------ #
    def _build(self, db) -> None:
        papers = db.query(
            Paper.id, Paper.title, Paper.year, Paper.citation_count, Paper.topic_id
        ).all()
        topics = {t.id: t.name for t in db.query(Topic).all()}
        self.topics = topics
        for pid, title, year, cites, tid in papers:
            self.graph.add_node(
                pid,
                title=title or "",
                year=year,
                citations=cites or 0,
                topic=topics.get(tid),
            )
        edges = db.query(Citation.paper_id, Citation.cited_paper_id).all()
        for src, dst in edges:
            if self.graph.has_node(src) and self.graph.has_node(dst):
                self.graph.add_edge(src, dst)

    # ------------------------------------------------------------------ #
    def _node(self, n: int, center: int | None = None) -> dict:
        d = self.graph.nodes.get(n, {})
        return {
            "id": int(n),
            "label": d.get("title", "")[:90],
            "year": d.get("year"),
            "citations": d.get("citations", 0),
            "topic": d.get("topic"),
            "is_center": n == center,
        }

    # ------------------------------------------------------------------ #
    @property
    def node_count(self) -> int:
        return self.graph.number_of_nodes()

    @property
    def edge_count(self) -> int:
        return self.graph.number_of_edges()

    def metrics(self) -> dict:
        g = self.graph
        und = g.to_undirected()
        return {
            "nodes": g.number_of_nodes(),
            "edges": g.number_of_edges(),
            "avg_degree": round(2 * g.number_of_edges() / max(1, g.number_of_nodes()), 2),
            "density": round(nx.density(und), 5),
            "clustering": round(nx.average_clustering(und), 4),
            "connected_components": nx.number_connected_components(und),
        }

    def pagerank(self, n: int = 20) -> list[dict]:
        pr = nx.pagerank(self.graph, alpha=0.85, max_iter=100)
        top = sorted(pr.items(), key=lambda kv: -kv[1])[:n]
        return [
            {
                "id": int(k),
                "score": round(v, 6),
                "label": self.graph.nodes[k].get("title", "")[:110],
                "year": self.graph.nodes[k].get("year"),
                "citations": self.graph.nodes[k].get("citations", 0),
                "topic": self.graph.nodes[k].get("topic"),
            }
            for k, v in top
        ]

    def communities(self, max_communities: int = 12) -> list[dict]:
        und = self.graph.to_undirected()
        comps = list(nx.community.greedy_modularity_communities(und))
        comps.sort(key=len, reverse=True)
        out = []
        for i, comp in enumerate(comps[:max_communities]):
            members = sorted(comp, key=lambda n: -self.graph.nodes[n].get("citations", 0))[:25]
            out.append(
                {
                    "id": i,
                    "size": len(comp),
                    "members": [self._node(n) for n in members],
                }
            )
        return out

    def ego(self, paper_id: int, depth: int = 2, max_nodes: int = 160) -> dict:
        if not self.graph.has_node(paper_id):
            return {"nodes": [], "edges": [], "center": paper_id}
        sub = nx.ego_graph(self.graph, paper_id, radius=max(1, depth))
        if sub.number_of_nodes() > max_nodes:
            keep = {paper_id}
            ranked = sorted(
                sub.nodes(), key=lambda n: -self.graph.nodes[n].get("citations", 0)
            )
            for n in ranked:
                if len(keep) >= max_nodes:
                    break
                keep.add(n)
            sub = sub.subgraph(keep)
        nodes = [self._node(n, paper_id) for n in sub.nodes()]
        edges = [{"source": u, "target": v, "kind": "cites"} for u, v in sub.edges()]
        return {"nodes": nodes, "edges": edges, "center": paper_id}

    def shortest_path(self, a: int, b: int) -> dict:
        try:
            path = nx.shortest_path(self.graph, a, b)
            return {
                "found": True,
                "length": len(path) - 1,
                "path": [{"id": int(n), "label": self.graph.nodes[n].get("title", "")[:90], "year": self.graph.nodes[n].get("year")} for n in path],
            }
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return {"found": False, "length": -1, "path": []}

    def co_citation(self, paper_id: int, limit: int = 8) -> list[dict]:
        """Papers frequently cited together with ``paper_id``."""
        citing = {u for u, _ in self.graph.in_edges(paper_id)}
        scores: dict[int, int] = {}
        for c in citing:
            for _, v in self.graph.out_edges(c):
                if v != paper_id:
                    scores[v] = scores.get(v, 0) + 1
        top = sorted(scores.items(), key=lambda kv: -kv[1])[:limit]
        return [self._node(n) for n, _ in top]

    def coupling(self, paper_id: int, limit: int = 8) -> list[dict]:
        """Papers sharing reference lists with ``paper_id`` (bibliographic coupling)."""
        refs = set(self.graph.successors(paper_id))
        scores: dict[int, int] = {}
        for n in self.graph.nodes():
            if n == paper_id:
                continue
            shared = refs & set(self.graph.successors(n))
            if shared:
                scores[n] = len(shared)
        top = sorted(scores.items(), key=lambda kv: -kv[1])[:limit]
        return [self._node(n) for n, _ in top]


_graph_cache: CitationGraph | None = None
_graph_cache_db = None


def get_citation_graph(db) -> CitationGraph:
    """Process-level cached graph; rebuilt when a new DB connection arrives
    with a different paper count (e.g. after seeding or fresh uploads)."""
    global _graph_cache, _graph_cache_db
    count = db.query(Paper.id).count()
    if _graph_cache is None or _graph_cache.node_count != count:
        _graph_cache = CitationGraph(db)
        _graph_cache_db = db
    return _graph_cache


def reset_graph_cache() -> None:
    global _graph_cache
    _graph_cache = None

def test_citation_metrics(client, auth_headers):
    resp = client.get("/api/v1/graph/citation/metrics", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["nodes"] > 0
    assert data["edges"] > 0


def test_citation_ego_graph(client, auth_headers):
    papers = client.get("/api/v1/papers?page_size=1", headers=auth_headers).json()["items"]
    if not papers:
        return
    pid = papers[0]["id"]
    resp = client.get(f"/api/v1/graph/citation/ego?paper_id={pid}&depth=2", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["center"] == pid
    assert isinstance(data["nodes"], list)


def test_pagerank(client, auth_headers):
    resp = client.get("/api/v1/graph/citation/pagerank?n=10", headers=auth_headers)
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert len(items) >= 1
    assert all("score" in i and "label" in i for i in items)


def test_knowledge_graph(client, auth_headers):
    papers = client.get("/api/v1/papers?page_size=1", headers=auth_headers).json()["items"]
    if not papers:
        return
    pid = papers[0]["id"]
    resp = client.get(f"/api/v1/graph/knowledge?paper_id={pid}&limit=20", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["nodes"]) >= 1
    assert len(data["node_types"]) >= 1


def test_topics_and_trends(client, auth_headers):
    resp = client.get("/api/v1/topics", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["items"]) > 0
    resp = client.get("/api/v1/trends/emerging", headers=auth_headers)
    assert resp.status_code == 200
    resp = client.get("/api/v1/trends/forecast", headers=auth_headers)
    assert resp.status_code == 200


def test_compare_papers(client, auth_headers):
    papers = client.get("/api/v1/papers?page_size=2", headers=auth_headers).json()["items"]
    if len(papers) < 2:
        return
    ids = [p["id"] for p in papers[:2]]
    resp = client.post(f"/api/v1/compare?paper_ids={ids[0]}&paper_ids={ids[1]}", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["count"] == 2
    assert len(data["matrix"]) == 2
    assert "methodology" in data["papers"][0]


def test_dashboard(client, auth_headers):
    resp = client.get("/api/v1/dashboard/overview", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["papers"] > 0
    assert data["embeddings"] > 0
    assert data["vector_size_bytes"] >= 0
    resp = client.get("/api/v1/dashboard/charts", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["research_growth"]) > 0

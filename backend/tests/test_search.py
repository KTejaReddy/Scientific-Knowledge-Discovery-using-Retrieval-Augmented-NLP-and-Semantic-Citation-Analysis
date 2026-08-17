def test_hybrid_search_returns_results(client, auth_headers):
    resp = client.post(
        "/api/v1/search/semantic",
        json={"query": "transformer language model attention", "mode": "hybrid", "page": 1, "page_size": 5},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 1
    assert len(data["items"]) >= 1
    first = data["items"][0]
    for key in ("id", "title", "similarity", "authors", "citation_count", "summary"):
        assert key in first, f"missing {key} in result payload"


def test_semantic_mode_scores(client, auth_headers):
    resp = client.post(
        "/api/v1/search/semantic",
        json={"query": "image segmentation deep learning", "mode": "semantic", "page_size": 5},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    scores = [i["similarity"] for i in resp.json()["items"]]
    assert scores == sorted(scores, reverse=True), "results should be ranked by similarity"


def test_boolean_mode(client, auth_headers):
    resp = client.post(
        "/api/v1/search/semantic",
        json={"query": "transformer AND (attention OR encoder) NOT decoding", "mode": "boolean", "page_size": 5},
        headers=auth_headers,
    )
    assert resp.status_code == 200


def test_filters(client, auth_headers):
    resp = client.post(
        "/api/v1/search/semantic",
        json={
            "query": "machine learning",
            "mode": "hybrid",
            "filters": {"year_from": 2022, "min_citations": 1},
            "page_size": 5,
        },
        headers=auth_headers,
    )
    assert resp.status_code == 200
    for item in resp.json()["items"]:
        assert item["year"] >= 2022


def test_search_options(client, auth_headers):
    resp = client.get("/api/v1/search/options", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["topics"]) > 0
    assert len(data["journals"]) > 0
    assert len(data["years"]) > 0

def test_rag_send_grounded_answer(client, auth_headers):
    resp = client.post(
        "/api/v1/chat/send",
        json={"message": "What are recent advances in language models?"},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["session_id"] > 0
    assert data["answer"]
    assert data["confidence"] >= 0.4
    assert isinstance(data["citations"], list)
    assert data["model"]  # local template or configured LLM


def test_rag_stream_events(client, auth_headers):
    with client.stream(
        "POST",
        "/api/v1/chat/stream",
        json={"message": "Compare BERT and RoBERTa."},
        headers=auth_headers,
    ) as resp:
        assert resp.status_code == 200
        body = "".join(resp.iter_text())
    assert "data:" in body
    assert "[DONE]" in body
    assert "done" in body


def test_chat_session_crud(client, auth_headers):
    resp = client.post("/api/v1/chat/sessions", json={"title": "Test session"}, headers=auth_headers)
    session_id = resp.json()["id"]
    resp = client.get("/api/v1/chat/sessions", headers=auth_headers)
    assert any(s["id"] == session_id for s in resp.json()["items"])
    resp = client.get(f"/api/v1/chat/sessions/{session_id}/messages", headers=auth_headers)
    assert resp.status_code == 200
    resp = client.delete(f"/api/v1/chat/sessions/{session_id}", headers=auth_headers)
    assert resp.status_code == 200


def test_workspace_bookmarks_and_collections(client, auth_headers):
    papers = client.get("/api/v1/papers?page_size=3", headers=auth_headers).json()["items"]
    if not papers:
        return
    pid = papers[0]["id"]
    resp = client.post(f"/api/v1/workspace/bookmarks?paper_id={pid}", headers=auth_headers)
    assert resp.status_code == 200
    bookmarks = client.get("/api/v1/workspace/bookmarks", headers=auth_headers).json()["items"]
    assert any(b["paper_id"] == pid for b in bookmarks)
    resp = client.post("/api/v1/workspace/collections", json={"name": "Test Collection", "paper_ids": [pid]}, headers=auth_headers)
    assert resp.status_code == 200
    cols = client.get("/api/v1/workspace/collections", headers=auth_headers).json()["items"]
    assert any(c["name"] == "Test Collection" for c in cols)

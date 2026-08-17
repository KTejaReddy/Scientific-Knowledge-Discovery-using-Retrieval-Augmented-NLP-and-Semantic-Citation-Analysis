def test_health(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_login_and_me(client, auth_headers):
    resp = client.get("/api/v1/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["email"] == "tester@scilens.ai"
    assert data["role"] == "researcher"
    assert data["limits"] > 0


def test_login_rejects_bad_password(client):
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "tester@scilens.ai", "password": "wrongpass"},
    )
    assert resp.status_code == 401


def test_rbac_guest_cannot_access_admin(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": "guest@scilens.ai", "password": "guestpass1", "full_name": "Guest", "role": "guest"},
    )
    if resp.status_code == 409:
        resp = client.post(
            "/api/v1/auth/login",
            json={"email": "guest@scilens.ai", "password": "guestpass1"},
        )
    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    resp = client.get("/api/v1/admin/users", headers=headers)
    assert resp.status_code == 403


def test_rate_limit_enforced(client, auth_headers):
    # Guests are limited to 10/min — fire 15 requests and expect a 429.
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": "rl@scilens.ai", "password": "rlpass123", "full_name": "RL", "role": "guest"},
    )
    if resp.status_code == 409:
        resp = client.post("/api/v1/auth/login", json={"email": "rl@scilens.ai", "password": "rlpass123"})
    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    statuses = []
    for _ in range(12):
        r = client.post("/api/v1/search/semantic", json={"query": "transformer"}, headers=headers)
        statuses.append(r.status_code)
    assert 429 in statuses, f"expected a rate-limit 429, got {statuses}"

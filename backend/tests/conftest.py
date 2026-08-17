"""Shared pytest fixtures.

Tests run against the local development database (expects a seeded corpus —
run ``python -m app.seed.generate --small`` first). A dedicated test user is
created per session.
"""
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="session")
def auth_headers(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "email": "tester@scilens.ai",
            "password": "testpass123",
            "full_name": "Test Researcher",
            "role": "researcher",
        },
    )
    if resp.status_code == 409:
        resp = client.post(
            "/api/v1/auth/login",
            json={"email": "tester@scilens.ai", "password": "testpass123"},
        )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="session")
def admin_headers(client):
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@scilens.ai", "password": "admin123"},
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

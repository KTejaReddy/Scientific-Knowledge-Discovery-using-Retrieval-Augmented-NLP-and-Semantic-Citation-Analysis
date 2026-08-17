"""Live smoke test: exercises the real app against the seeded corpus via TestClient."""
import json
import os
import sys

os.environ.setdefault("APP_DATABASE_URL", "sqlite:///./scilens.db")

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402

c = TestClient(app)
results = []


def check(name, ok, detail=""):
    results.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  -> {detail}" if detail else ""))


# 1. Health
r = c.get("/api/health")
check("health", r.status_code == 200, r.text[:120])
P = "/api/v1"

# 2. Login as admin
r = c.post(P + "/auth/login", json={"email": "admin@scilens.ai", "password": "admin123"})
check("login admin", r.status_code == 200, r.text[:160])
if r.status_code != 200:
    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")
    sys.exit(1)
token = r.json()["access_token"]
h = {"Authorization": f"Bearer {token}"}

# 3. Dashboard analytics
r = c.get(P + "/dashboard/overview", headers=h)
check("dashboard overview", r.status_code == 200, r.text[:80])
if r.status_code == 200:
    try:
        d = r.json()
        check("dashboard has paper count", d.get("papers", 0) >= 9000, f"papers={d.get('papers')}")
    except Exception:
        check("dashboard has paper count", False, "non-JSON body")
r = c.get(P + "/dashboard/charts", headers=h)
check("dashboard charts", r.status_code == 200, r.text[:80])

# 4. Semantic search
r = c.post(P + "/search/semantic", json={"query": "transformer attention mechanisms", "mode": "hybrid", "page": 1, "page_size": 5}, headers=h)
check("semantic search", r.status_code == 200, r.text[:120])
if r.status_code == 200:
    try:
        body = r.json()
        items = body.get("items", [])
        check("search returns results", len(items) > 0, f"n={len(items)}")
        if items:
            check("results have scores", "similarity" in items[0] or "score" in items[0], str(items[0].keys()))
    except Exception:
        check("search returns results", False, "non-JSON body")

# 5. RAG chat
r = c.post(P + "/chat/send", json={"message": "What are the main approaches to representation learning?"}, headers=h)
check("rag chat", r.status_code == 200, r.text[:200])
if r.status_code == 200:
    body = r.json()
    check("chat has answer", bool(body.get("answer")), f"len={len(body.get('answer',''))}")
    check("chat has citations", len(body.get("citations", [])) > 0, f"cites={len(body.get('citations', []))}")

# 6. Citation graph
r = c.get(P + "/graph/citation/ego", params={"paper_id": 1, "depth": 2}, headers=h)
check("citation graph", r.status_code == 200, r.text[:200])
if r.status_code == 200:
    g = r.json()
    check("graph has nodes/edges", len(g.get("nodes", [])) > 0 and len(g.get("edges", [])) > 0,
          f"nodes={len(g.get('nodes',[]))} edges={len(g.get('edges',[]))}")

# 7. Knowledge graph
r = c.get(P + "/graph/knowledge", params={"limit": 20}, headers=h)
check("knowledge graph", r.status_code == 200, r.text[:200])

# 8. Topics
r = c.get(P + "/topics", headers=h)
check("topics", r.status_code == 200, r.text[:80])
if r.status_code == 200:
    try:
        check("topics list", len(r.json().get("items", [])) > 0, f"n={len(r.json().get('items', []))}")
    except Exception:
        check("topics list", False, "non-JSON body")

# 9. Trends
r = c.get(P + "/trends/publications", headers=h)
check("trends publications", r.status_code == 200, r.text[:120])
r = c.get(P + "/trends/emerging", headers=h)
check("trends emerging", r.status_code == 200, r.text[:120])
r = c.get(P + "/trends/forecast", headers=h)
check("trends forecast", r.status_code == 200, r.text[:120])

# 10. Gaps
r = c.get(P + "/gaps", headers=h)
check("gaps", r.status_code == 200, r.text[:120])
if r.status_code == 200:
    try:
        check("gaps summary", len(r.json().get("items", [])) > 0, f"n={len(r.json().get('items', []))}")
    except Exception:
        check("gaps summary", False, "non-JSON body")

# 11. Papers list with filters
r = c.get(P + "/papers", params={"page": 1, "page_size": 3}, headers=h)
check("papers list", r.status_code == 200, r.text[:160])

# 12. Vector store explorer
r = c.get(P + "/vector/explorer", headers=h)
check("vector explorer", r.status_code == 200, r.text[:160])
if r.status_code == 200:
    try:
        v = r.json()
        check("vector has count", v.get("count", 0) >= 9000, f"count={v.get('count')}")
    except Exception:
        check("vector has count", False, "non-JSON body")

# 13. Literature review generation
r = c.post(P + "/reviews", json={"scope": "graph neural networks", "focus": "architectures", "n_papers": 8}, headers=h)
check("lit review create", r.status_code == 200, r.text[:120])
if r.status_code == 200:
    try:
        rid = r.json().get("review", {}).get("id") or r.json().get("id")
        check("lit review has sections", len(r.json().get("sections", [])) >= 4, f"sections={len(r.json().get('sections', []))}")
    except Exception:
        rid = None
        check("lit review has sections", False, "non-JSON body")

# 14. Integrations list
r = c.get(P + "/integrations", headers=h)
check("integrations list", r.status_code == 200, r.text[:160])
if r.status_code == 200:
    try:
        items = r.json().get("items", [])
        check("integrations have providers", len(items) >= 10, f"n={len(items)}")
    except Exception:
        check("integrations have providers", False, "non-JSON body")

# 15. Workspace + collections
r = c.get(P + "/workspace/collections", headers=h)
check("collections", r.status_code == 200, r.text[:160])

print("\n=== SUMMARY ===")
passed = sum(1 for _, ok, _ in results if ok)
print(f"{passed}/{len(results)} checks passed")
sys.exit(0 if passed == len(results) else 1)

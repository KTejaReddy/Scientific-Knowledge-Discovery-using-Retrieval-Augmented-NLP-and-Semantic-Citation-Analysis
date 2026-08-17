# Testing Guide

## Backend (pytest — 21 integration tests)

```bash
cd backend
python -m app.seed.generate --small     # corpus required by tests
python -m pytest tests/ -q              # full suite
python -m pytest tests/test_auth.py -q  # single file
```

| File | Covers |
|---|---|
| `test_auth.py` | health, login/register, `me`, wrong-password rejection, RBAC 403 for guests, **rate-limit 429** |
| `test_search.py` | hybrid results + payload shape, semantic ranking order, boolean mode, filters, filter options |
| `test_rag.py` | grounded answer + citations + confidence, **SSE streaming** events, chat session CRUD |
| `test_graph.py` | citation metrics, ego graph, PageRank, knowledge graph, topics/trends, comparison, dashboard |

### Test doubles & notes

- Tests run against the real FastAPI app (`TestClient`) and the seeded SQLite dev DB —
  integration-style, exercising the full stack (routers → services → DB → vector store).
- Deterministic seed (42) keeps search/rag assertions stable.
- `test_rate_limit_enforced` verifies the guest budget (10/min) returns 429.

## Frontend (vitest)

```bash
cd frontend
npm run typecheck     # tsc --noEmit (strict)
npm run build         # production bundle
npx vitest run        # unit tests
```

Add unit tests under `frontend/src/**/*.test.tsx` (jsdom environment configured in
`vite.config.ts`).

## Manual smoke checklist

1. Login as `admin@scilens.ai / admin123` → dashboard loads charts + stats.
2. Semantic Search: "attention mechanisms for low-resource translation" → ranked results with scores.
3. Assistant: ask a question → streamed, cited answer; click a citation chip → paper drawer.
4. Citation Explorer: enter a paper ID (e.g. `1`) → ego graph renders; switch layouts.
5. Knowledge Graph: pick a topic → typed nodes/edges with legend.
6. Topics → "Run Discovery Model" → progress bar → completed banner.
7. Gaps → "Run Analysis" → gap cards with ideas; export report.
8. Compare: add 2–3 papers → matrix + comparison table.
9. Reviews: generate a review → preview → export MD/DOCX/PDF.
10. Integrations: test a public provider (arXiv/Crossref/Semantic Scholar) → ok + latency.
11. Vector Explorer → backend/dim/count/size + retrieval percentiles.
12. Admin → change a user's role → appears in Audit Logs.

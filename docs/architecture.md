# Architecture Guide

## 1. Overview

SciLens is a modular, service-oriented monorepo with a strict separation between
presentation (React SPA), API (FastAPI), domain services (NLP / RAG / citation / KG /
analytics) and storage (SQL + vector index). Every module is independent and testable.

```
┌────────────────────────────────────────────────────────────────┐
│                        React SPA (Vite)                         │
│  TanStack Query · Framer Motion · Recharts · Cytoscape/ReactFlow│
└──────────────────────────────┬─────────────────────────────────┘
                               │ REST + SSE + WebSocket (JWT)
┌──────────────────────────────▼─────────────────────────────────┐
│                     FastAPI application layer                   │
│  Routers → Schemas (Pydantic) → Dependencies (JWT/RBAC/limits)  │
└──────────────────────────────┬─────────────────────────────────┘
                               ▼
┌────────────────────────────────────────────────────────────────┐
│                        Service layer                            │
│ ┌──────────┬──────────┬──────────┬──────────┬────────────────┐  │
│ │  NLP     │ Embedding│ Retrieval│  RAG     │  Citation/KG    │  │
│ ├──────────┼──────────┼──────────┼──────────┼────────────────┤  │
│ │ Topics   │ Trends   │ Gaps     │ Compare  │ Review/Summarize│ │
│ │ Analytics│ Jobs     │ Integr.  │ Vector   │ Workspace       │  │
│ └──────────┴──────────┴──────────┴──────────┴────────────────┘  │
└───────────────┬──────────────────────────────┬──────────────────┘
                ▼                              ▼
┌───────────────────────────────┐  ┌──────────────────────────────┐
│ SQLAlchemy (SQLite/Postgres)  │  │ VectorStore (numpy/FAISS/    │
│ 26 tables, Alembic migrations │  │ Chroma) — data/vectors/*.npy │
└───────────────────────────────┘  └──────────────────────────────┘
```

## 2. Design patterns

- **Repository / DAO** — all persistence flows through SQLAlchemy models exposed by
  service functions; routers never touch SQL directly.
- **Service layer** — one module per capability (`services/nlp.py`, `services/rag.py`, …).
  Services are pure-Python functions over a `Session`, making them unit-testable.
- **Context providers (frontend)** — `AuthProvider`, `ToastProvider`, `QueryClientProvider`
  wrap the app; hooks (`useAuth`, `useToast`, `useStreamChat`) expose state.
- **Module registry** — `api/router.py` registers every router under `/api/v1`;
  `services/jobs.py` is a dispatch table so background tasks are pluggable.
- **Event bus / notifications** — the `TaskManager` publishes task updates to all WebSocket
  clients; `services/jobs.dispatch()` is the job registry.
- **Plugin architecture** — `EmbeddingEngine` (transformer → TF-IDF hash), vector backends
  (numpy/FAISS/Chroma via one interface), LLM providers (7 OpenAI-compatible + Anthropic +
  Gemini + Ollama) and 18 integrations are all registry-driven; adding one is a dict entry.

## 3. Module independence

- **Backend**: each `app/api/*.py` router + `app/services/*.py` service pair is
  self-contained; shared infrastructure lives in `app/core/`.
- **Frontend**: each `src/pages/*.tsx` module imports only shared UI + the API client.
  Removing a module never breaks another.

## 4. Data flow — a semantic search

```
query ──► POST /api/v1/search/semantic
   ├─► SQL filters (year/topic/journal/author/citations)
   ├─► keyword candidates (LIKE over title/abstract)
   ├─► vector candidates (cosine over embedding matrix)
   ├─► fusion: 0.6·vector + 0.4·lexical
   ├─► rerank: +log1p(citations)·0.012
   ├─► serialize (summary, contributions, related, authors)
   └─► persist SearchLog (latency, top score) → dashboard telemetry
```

## 5. Failure handling

- Optional ML deps are feature-gated: missing sentence-transformers → hashed TF-IDF;
  missing PDF parsers → clear 422; missing LLM key → grounded local template engine.
- The task manager catches job exceptions, persists them on the `tasks` row and notifies
  the UI over WebSocket.
- Rate limiting returns 429 with the role limit; RBAC returns 403; validation returns 422.

# Folder Structure

```
├── README.md                     # project overview + quick start
├── docker-compose.yml            # backend + frontend + postgres + redis
├── .github/workflows/ci.yml      # CI/CD pipeline
├── scripts/
│   └── dev.sh                    # one-command developer bootstrap
├── docker/
│   ├── Dockerfile.backend        # python:3.12-slim + ML extras
│   ├── Dockerfile.frontend       # node build → nginx
│   └── nginx.conf                # SPA + /api + /ws proxy
│
├── backend/
│   ├── requirements.txt          # core runtime (all-platform wheels)
│   ├── requirements-ml.txt       # optional heavy ML/PDF/export deps
│   ├── .env.example
│   ├── run.py                    # dev server
│   ├── alembic.ini / alembic/    # migration scaffolding
│   ├── app/
│   │   ├── main.py               # FastAPI app, lifespan, SPA serving, WS
│   │   ├── core/                 # config · security(JWT/encrypt) · deps
│   │   │   ├── config.py         #   (RBAC + rate limiting) · tasks(TaskManager)
│   │   │   ├── security.py       #   · logging(audit helper) · rate_limit.py
│   │   │   ├── deps.py
│   │   │   └── tasks.py
│   │   ├── db/                   # base · session (SQLite/Postgres)
│   │   ├── models/               # 26 SQLAlchemy tables across 4 files
│   │   │   ├── user.py           #   users + roles + AI limits
│   │   │   ├── library.py        #   papers/authors/institutions/journals/topics/citations/chunks
│   │   │   ├── workspace.py      #   chat/notes/collections/annotations/mindmaps/reviews
│   │   │   └── analytics.py      #   audit/search_logs/integrations/gaps/trends/tasks
│   │   ├── schemas.py            # Pydantic request models
│   │   ├── api/                  # 12 routers + aggregator
│   │   │   ├── router.py
│   │   │   ├── auth.py · papers.py · search.py · chat.py
│   │   │   ├── graph.py · analytics.py · intelligence.py
│   │   │   ├── workspace.py · integrations.py · admin.py
│   │   │   └── vector.py · export.py
│   │   ├── services/             # domain engines (pure functions over Session)
│   │   │   ├── nlp.py · embeddings.py · vector_store.py · retrieval.py
│   │   │   ├── rag.py · mock_llm.py · integrations.py
│   │   │   ├── citation.py · knowledge_graph.py
│   │   │   ├── topics.py · trends.py · gaps.py
│   │   │   ├── summarize.py · compare.py · review.py
│   │   │   ├── analytics.py · serializers.py · jobs.py · pdf.py
│   │   ├── seed/
│   │   │   ├── vocab.py          # 100 topics · methods · datasets · venues · names
│   │   │   └── generate.py       # deterministic corpus generator (10k papers)
│   └── tests/
│       ├── conftest.py
│       ├── test_auth.py · test_search.py · test_rag.py · test_graph.py
│
└── frontend/
    ├── package.json · vite.config.ts · tsconfig.json
    ├── tailwind.config.js · postcss.config.js · index.html
    └── src/
        ├── main.tsx · App.tsx · index.css   # theme tokens, glass utilities
        ├── lib/                              # api.ts · auth.tsx · toast.tsx · types.ts
        ├── hooks/useSSE.ts                   # streaming chat hook
        ├── components/
        │   ├── ui.tsx                        # design system (Button/Card/Table/Dialog/…)
        │   ├── layout.tsx                    # sidebar + header shell
        │   ├── charts.tsx                    # Recharts wrappers
        │   ├── graphs.tsx                    # Cytoscape + React Flow pipeline
        │   └── markdown.tsx                  # lightweight renderer
        └── pages/                            # 28 feature modules
            ├── Login.tsx · Dashboard.tsx · Library.tsx · Papers.tsx
            ├── SemanticSearch.tsx · Assistant.tsx · RagWorkspace.tsx
            ├── CitationExplorer.tsx · KnowledgeGraph.tsx
            ├── Trends.tsx · Topics.tsx · Gaps.tsx · Compare.tsx
            ├── LiteratureReview.tsx · Timeline.tsx
            ├── Authors.tsx · Institutions.tsx · Journals.tsx
            ├── VectorExplorer.tsx · Bookmarks.tsx · Collections.tsx
            ├── Annotations.tsx · Integrations.tsx · AuditLogs.tsx
            ├── Settings.tsx · AdminUsers.tsx · Workspace.tsx · NotFound.tsx
```

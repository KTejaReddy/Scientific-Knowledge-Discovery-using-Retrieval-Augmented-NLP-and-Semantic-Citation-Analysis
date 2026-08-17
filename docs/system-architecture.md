# System Architecture

## Deployment topology

```mermaid
flowchart LR
    subgraph Browser
        UI[React SPA<br/>Vite · Tailwind · Recharts · Cytoscape]
    end
    UI -->|HTTPS /api/*| NGINX[nginx<br/>SPA + reverse proxy]
    UI -->|WSS /ws/*| NGINX

    NGINX --> API[FastAPI · uvicorn]
    API -->|SQLAlchemy| PG[(PostgreSQL 16)]
    API -->|caching| RD[(Redis 7)]
    API -->|vectors| VS[(data/vectors/*.npy<br/>numpy / FAISS / Chroma)]
    API -->|SSE| UI
    API -->|task loop| TASK[TaskManager<br/>asyncio + thread pool]
    TASK -->|WebSocket| UI
    API -->|HTTPS| LLM[LLM Providers<br/>OpenAI · Gemini · Groq · Ollama…]
    API -->|HTTPS| LIT[Literature APIs<br/>arXiv · Crossref · Semantic Scholar…]
```

## Module dependency graph (backend)

```mermaid
flowchart TD
    R[Routers app/api] --> S[Schemata]
    R --> D[Deps: JWT · RBAC · RateLimit]
    R --> SRV[Services]
    SRV --> NLP[NLP: clean/chunk/keywords]
    SRV --> EMB[Embeddings: ST → TFIDF-hash]
    SRV --> VS[VectorStore]
    SRV --> RET[Retrieval: hybrid fusion]
    SRV --> RAG[RAG + citation validation]
    SRV --> CIT[Citation: NetworkX analytics]
    SRV --> KG[Knowledge Graph]
    SRV --> TP[Topics · Trends · Forecast]
    SRV --> GP[Gaps · Compare · Review]
    SRV --> AN[Analytics · Rankings]
    SRV --> INT[Integrations registry]
    SRV --> JOB[Jobs dispatch table]
    JOB --> TASK[TaskManager]
    ALL --> DB[(Database)]
    ALL --> VS
```

## Frontend structure

```mermaid
flowchart TD
    APP[App.tsx] --> QP[QueryClientProvider]
    APP --> AP[AuthProvider]
    APP --> TP[ToastProvider]
    APP --> RT[Routes × 28]
    RT --> SH[AppShell: Sidebar + Header]
    SH --> PG[Feature Pages]
    PG --> UI[ui.tsx primitives]
    PG --> CH[charts.tsx · Recharts]
    PG --> GR[graphs.tsx · Cytoscape/ReactFlow]
    PG --> MD[markdown.tsx renderer]
    PG --> API[lib/api.ts axios + JWT]
    PG --> SSE[hooks/useSSE.ts streaming]
```

## Pipeline (RAG request)

```mermaid
flowchart LR
    Q[Query] --> RET[Hybrid Retrieval<br/>vec 0.6 + lex 0.4]
    RET --> RK[Rerank<br/>+citation boost]
    RK --> CH[Chunking top-8]
    CH --> PB[Prompt Builder<br/>grounded context [1..n]]
    PB --> LLM[LLM / Local template]
    LLM --> CV[Citation Validation]
    CV --> ANS[Grounded Answer + sources]
```

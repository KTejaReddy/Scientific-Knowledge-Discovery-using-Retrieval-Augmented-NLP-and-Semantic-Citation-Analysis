# Project Explanation

## The problem

Researchers spend a huge share of their time searching, reading and comparing papers to
identify related work, influential papers, research gaps, trends and future directions.
Classic academic search engines (PubMed, Google Scholar-class) are **lexical** — they match
words, not meaning; they return lists, not insight; and they offer no AI-assisted synthesis.

## The idea

Build an **enterprise AI research intelligence platform** that combines:

1. **Transformer embeddings** — papers become vectors in a semantic space, so "models for
   low-resource translation" finds conceptually related work even without shared keywords.
2. **Vector + lexical hybrid retrieval** — semantic recall with precise keyword control,
   reranked by citation authority.
3. **Retrieval-Augmented Generation (RAG)** — an assistant that answers questions
   *grounded in the corpus*, citing the exact papers it used (hallucination-resistant).
4. **Citation graph analysis** — PageRank influence, communities, shortest citation paths,
   co-citation and bibliographic coupling (classic bibliometrics, computed live).
5. **Knowledge graphs** — typed entities (authors, methods, datasets, topics, institutions)
   and typed relations extracted from the corpus.
6. **Knowledge discovery** — topic modeling, trend forecasting, research-gap mining and
   structured literature reviews generated automatically.

## Architecture in one paragraph

A modular monorepo: a **React 18 + TypeScript SPA** (Vite, Tailwind, shadcn-style UI,
Recharts, Cytoscape, React Flow, TanStack Query) talks over REST/SSE/WebSocket to a
**FastAPI** backend organized into routers → services → storage. Domain engines — NLP,
embeddings, retrieval, RAG, citation, knowledge graph, topics, trends, gaps, comparison,
reviews — are independent, dependency-injected modules behind a job registry. Storage is
SQLAlchemy (SQLite dev / PostgreSQL prod) plus a pluggable vector store (numpy/FAISS/Chroma)
persisted to `data/vectors/`. Everything degrades gracefully: no GPU? TF-IDF-hash
embeddings. No LLM key? a grounded local template engine. No PDF parser? clear 422.

## Why it is a credible B.Tech final-year major project

- **Full stack**: 26 frontend modules, 60+ endpoints, 26 tables, background workers,
  WebSockets, SSE, auth/RBAC/audit/rate-limiting.
- **Real ML**: sentence-transformer embeddings, hybrid retrieval, RAG with citation
  validation, PageRank/community analysis, topic modeling, regression forecasting.
- **Data at scale**: a deterministic generator produces 10k papers / 5k authors / 500
  institutions / 300 journals / 100 topics / 55k citations with real embeddings — the
  entire platform runs against a corpus big enough to make search and analytics meaningful.
- **Production-ready**: Docker, docker-compose (Postgres + Redis), GitHub Actions CI,
  Render/Vercel deployment guides, 21 integration tests, comprehensive docs.
- **Demoable in 5 minutes**: seed → login (admin@scilens.ai / admin123) → search, chat,
  explore graphs, detect gaps, generate a literature review.

## Key design decisions

| Decision | Why |
|---|---|
| Hybrid retrieval over pure vector | vector-only misses exact terms; lexical-only misses meaning |
| Citation boost in ranking | mimics "authoritative papers first" behavior of commercial tools |
| Grounded local fallback LLM | platform is fully functional offline; honesty about provenance |
| Feature-gated ML extras | install footprint stays small; upgrades are one command |
| Deterministic seeded corpus | reproducible demos, tests, and viva demonstrations |
| Encrypted API keys at rest | real-world security posture (Fernet) |
| Role-based AI limits | enterprise concern: different roles get different quotas |

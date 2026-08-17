# Presentation Guide

A complete walkthrough for presenting "Scientific Knowledge Discovery using Retrieval-Augmented NLP and Semantic Citation Analysis" — from the opening slide to the live demo and Q&A.

---

## 1. Presentation Structure (12–15 minutes)

| # | Section | Time | Slides |
|---|---------|------|--------|
| 1 | Hook & Problem Statement | 1 min | 1–2 |
| 2 | Objectives & Scope | 1 min | 3 |
| 3 | Architecture Overview | 2 min | 4–6 |
| 4 | AI Pipeline Deep-Dive | 3 min | 7–9 |
| 5 | Feature Walkthrough (live demo) | 5 min | 10–14 |
| 6 | Results & Performance | 1.5 min | 15–16 |
| 7 | Future Scope & Conclusion | 1.5 min | 17–18 |

---

## 2. Slide-by-Slide Script

### Slide 1 — Title
- "Scientific Knowledge Discovery using Retrieval-Augmented NLP and Semantic Citation Analysis"
- Team members, guide, institution, year.

### Slide 2 — The Problem
- Researchers spend 30–40% of their time searching and reading papers (real stat: literature search is a leading research bottleneck).
- Search engines return keyword matches, not understanding.
- No AI-assisted discovery of gaps, trends, or influential work.
- **Hook line:** "Today, we turn a paper repository into an intelligent research co-pilot."

### Slide 3 — Objectives
- Semantic (not just keyword) search over 10,000+ papers.
- Grounded, citation-backed Q&A (RAG) that avoids hallucination.
- Citation graph analytics — influence, communities, paths.
- Automatic topic discovery, trend analysis, and research-gap detection.
- AI-generated literature reviews and paper comparisons.
- Enterprise-grade: roles, audit, security, integrations, observability.

### Slide 4 — System Architecture (use `docs/system-architecture.md` diagram)
- **Three tiers:** React/Vite frontend → FastAPI backend → NLP/RAG/analytics engines.
- **Data layer:** SQLite/PostgreSQL (SQLAlchemy), FAISS vector store, storage for PDFs.
- **Cross-cutting:** JWT + RBAC, rate limiting, audit logging, background task manager, event bus.

### Slide 5 — The AI Pipeline (use `docs/ai-pipeline.md`)
Walk the loop on the whiteboard or diagram:
```
PDF → Parse → Clean → Chunk → Embed (MiniLM-L6-v2) → FAISS
Query → Embed → Hybrid Retrieval (vector + keyword + filters)
      → Rerank → Prompt Builder → LLM → Citation Validation → Answer
```

### Slide 6 — Citation & Knowledge Graphs
- Citation network: nodes = papers, edges = citations.
- Metrics: in-degree influence, PageRank, community detection, shortest paths, co-citation.
- Knowledge graph: typed nodes (authors, methods, datasets, tasks) and relations (improves, evaluated-on, compared-with).

### Slides 7–9 — Key Algorithms (pick the strongest 3)
1. **Embedding + FAISS ANN search** — cosine similarity over 384-d MiniLM vectors.
2. **Hybrid retrieval + reranking** — BM25 keyword ∩ vector recall, then score fusion with recency/citation boosts.
3. **BERTopic-style topic modeling** — embeddings + UMAP + HDBSCAN clustering → interpretable topics with representative papers.
4. **Gap detection** — co-occurrence rarity + growth slopes + missing-pair analysis.
5. **Graph analytics** — PageRank, community detection (Louvain), shortest citation paths.

### Slides 10–14 — LIVE DEMO (see demo script below)

### Slide 15 — Results & Performance
- 10,000 papers · 5,000 authors · 500 institutions · 300 journals · 55,000+ citations · 10,000 real transformer embeddings.
- Query latency: ~30–80 ms retrieval; RAG answer in seconds.
- 21 automated backend tests passing; type-safe frontend; zero-known-crash build.

### Slide 16 — Security & Enterprise Features
- JWT auth, 6 roles, encrypted API keys, audit logs, rate limiting.
- 20+ integrations (OpenAI, arXiv, Semantic Scholar, Zotero, …).

### Slide 17 — Future Scope (from `docs/future-scope.md`)
- Fine-tuned domain embedding models, reranker training, live arxiv ingestion, multimodal papers, on-prem LLM, tenant isolation.

### Slide 18 — Thank You / Q&A
- One-line summary + invite questions.

---

## 3. Live Demo Script (5 minutes, rehearsed)

**Preparation checklist (the night before):**
- [ ] Backend running: `cd backend && python run.py` (or `scripts/dev.sh`).
- [ ] Frontend running: `cd frontend && npm run dev`.
- [ ] Seed corpus present (ask: `python -c "import sqlite3; print(sqlite3.connect('backend/scilens.db').execute('select count(*) from papers').fetchone())"`).
- [ ] Disable screensaver & notifications. Browser zoom 100%. Test the demo laptop projector beforehand.
- [ ] Have a fallback: refresh page, restart server. Know where the logs are.

**Demo flow (60–90s per step):**
1. **Dashboard (30s)** — show the KPI cards (indexed papers, citations, embeddings, vector size), charts (publication timeline, topic distribution, author rankings). Say: "Every number here is computed live from the database."
2. **Semantic Search (60s)** — type a natural-language query: `"contrastive learning for representation in medical nlp"`. Point out similarity scores, filters (year, author, journal), citation counts, key contributions. Then do a keyword search and contrast: "Notice the semantic query returns conceptually related papers even without shared keywords."
3. **AI Assistant / RAG Chat (90s)** — ask "What are the main approaches to self-supervised representation learning?" Show the streamed answer, inline citations [1][2], confidence, and the retrieved-chunk evidence panel. Emphasize grounded answers.
4. **Citation Explorer (60s)** — search a paper, show its neighborhood, click a node, show influence metrics and shortest path between two papers.
5. **Knowledge Graph (45s)** — show typed nodes (method → improves → task) and filter by relation type.
6. **Topic Modeling & Trends (45s)** — show topic cards with keywords and representative papers, then the trend/forecast chart.
7. **Gap Analysis (30s)** — show a research gap report with future-work suggestions.
8. **Bonus if time:** Literature Review generation + DOCX export; paper comparison table.

**Anticipate failure:** If the LLM provider isn't configured, the mock LLM still produces grounded, citation-validated answers — say: "The platform degrades gracefully to a deterministic fallback so the demo never blocks on external APIs."

---

## 4. Q&A Prep — Most Likely Questions

| Question | Short answer |
|----------|--------------|
| Why RAG instead of fine-tuning? | RAG grounds answers in retrievable evidence, updates without retraining, and cites sources — reducing hallucination and cost. |
| What embeddings do you use? | Sentence-transformers `all-MiniLM-L6-v2`, 384-dim; cached locally; abstracted behind an `EmbeddingService` so you can swap in any model. |
| How do you prevent hallucination? | Retrieval-grounded prompting, citation validation against retrieved chunks, confidence scores, and a deterministic mock fallback when no LLM key is set. |
| Why FAISS over a full vector DB? | FAISS gives fast ANN search with zero external infra for the default deployment; the `VectorStore` service provides a Milvus/Chroma abstraction. |
| How is this different from Google Scholar? | Scholar is keyword + citation counts; this adds embeddings, RAG chat, topic discovery, gap analysis, and literature reviews. |
| How do you measure "semantic accuracy"? | Approximate: hybrid retrieval hit-rate on held-out queries, citation coverage of answers, and human-judged relevance sampling. |
| How are API keys stored? | AES-256-GCM encrypted at rest via `cryptography`, decrypted only at call time. |
| What's the database schema? | ~30 tables: users, papers, authors, institutions, journals, citations, embeddings, topics, chats, collections, integrations, audit logs (see `docs/database-schema.md`). |
| Scalability? | Stateless API + background workers; PostgreSQL + Redis ready via env config; worker queue for indexing; vector store swappable. |

---

## 5. Tips & Traps

- **Never read slides.** Talk to the audience; glance at slides for numbers only.
- **Show, don't tell** — the live demo is your strongest evidence. Rehearse it 3 times.
- Keep the demo **on the backend data you seeded**; do not rely on live API calls to arxiv during the talk.
- If asked "who is this for": universities, labs, R&D teams, and grant reviewers.
- Print `docs/system-architecture.md` and `docs/database-schema.md` as handouts.
- Practice the 1-minute "elevator pitch":
  > "We built a platform that ingests the scientific literature, embeds it semantically, and lets researchers chat with it — surfacing grounded answers, citation networks, emerging topics, and research gaps that keyword search simply cannot reveal."

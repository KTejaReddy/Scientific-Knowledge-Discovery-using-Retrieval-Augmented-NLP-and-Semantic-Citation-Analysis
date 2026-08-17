# Viva Questions & Model Answers

A curated question bank for the project viva — organized by topic, with crisp model answers. Use these to rehearse with teammates.

---

## 1. Project Overview

**Q1. What is the project about?**
> A platform that applies retrieval-augmented NLP and semantic citation analysis to the scientific literature, enabling researchers to search semantically, chat with grounded AI assistants, and discover citations, topics, trends, and research gaps — over a corpus of 10,000+ papers.

**Q2. What is the core problem you are solving?**
> Researchers spend disproportionate time searching and reading to find gaps, trends, and related work. Keyword search returns matches without understanding. We replace it with semantic retrieval and AI-assisted knowledge discovery.

**Q3. Why RAG and why not fine-tuning?**
> RAG retrieves evidence at query time, grounds every answer in retrieved chunks, cites sources, needs no retraining to update knowledge, and is far cheaper than fine-tuning. Fine-tuning changes model weights and cannot cite or update easily.

---

## 2. NLP & Embeddings

**Q4. What is an embedding?**
> A dense vector representation of text such that semantically similar texts are close in vector space. We use sentence-transformers `all-MiniLM-L6-v2` producing 384-dim vectors.

**Q5. How is a paper embedded?**
> The abstract (plus title and keywords) is cleaned, chunked, and embedded; each paper's chunks are stored in FAISS with metadata, so retrieval can return chunk-level evidence.

**Q6. What is cosine similarity?**
> `cos(θ) = (A·B)/(‖A‖‖B‖)` — the angle between two vectors, ranging −1 to 1; it measures semantic closeness independent of magnitude.

**Q7. Difference between keyword and semantic search?**
> Keyword (BM25) matches exact tokens; semantic search matches meaning. Semantic finds "how does contrastive learning work" against papers that never use those exact words. We support both, and combine them in hybrid search.

**Q8. What is a transformer?**
> A neural architecture based on self-attention that weighs the relevance of every token to every other, enabling context-aware representations. BERT/RoBERTa are encoder transformers used for embeddings.

---

## 3. Retrieval-Augmented Generation

**Q9. Explain the RAG pipeline.**
> 1) Index: parse → clean → chunk → embed → FAISS. 2) Query: embed the question, retrieve top-k via hybrid search. 3) Rerank and filter. 4) Build a prompt with retrieved evidence. 5) LLM generates a grounded answer. 6) Citation validation: every cited chunk must actually be in the retrieved evidence.

**Q10. How do you avoid hallucination?**
> Ground the prompt strictly in retrieved chunks, instruct the model to answer from evidence only, validate citations against the retrieved set, and show confidence + the evidence panel. When no external LLM key is set, a deterministic mock generator produces grounded answers — the platform never silently invents content.

**Q11. What is chunking and why chunk?**
> Long papers exceed model context limits and bury relevant content. Chunking splits text into coherent ~256-token units (with overlap) so retrieval can locate the exact evidence paragraph.

**Q12. What is a reranker?**
> A second-stage model that re-scores top-k candidates with cross-attention for higher precision. Our pipeline includes a rerank stage; it is swappable for a trained cross-encoder.

---

## 4. Vector Search & Storage

**Q13. Why FAISS?**
> FAISS (Facebook AI Similarity Search) provides fast approximate nearest-neighbor search on dense vectors — millions of vectors in milliseconds — with zero external infrastructure. It is abstracted behind a `VectorStore` service so ChromaDB/Milvus can be swapped in.

**Q14. What is ANN vs exact search?**
> Exact kNN scans all vectors; ANN (e.g., IVF/HNSW) trades a little accuracy for orders-of-magnitude speed via indexing/partitioning.

**Q15. Hybrid search — how does it work here?**
> Vector similarity is fused with BM25 keyword score (weighted sum, plus recency and citation-count boosts) and optional metadata filters (year, author, journal, topic, citations).

---

## 5. Citation Analysis & Graphs

**Q16. What can you compute on a citation graph?**
> In-degree (citation count), PageRank (influence), community detection (Louvain), shortest citation paths, co-citation and bibliographic coupling, and clustering of research fronts.

**Q17. What is co-citation vs bibliographic coupling?**
> Co-citation: two papers are similar if they are cited together by others. Bibliographic coupling: two papers are similar if they cite the same references. Both measure relatedness from the citation graph.

**Q18. What is PageRank and why is it useful?**
> A recursive measure of importance: a paper is influential if influential papers cite it. It surfaces landmark papers that raw counts may underrate.

**Q19. What is the knowledge graph?**
> A typed graph of entities (authors, methods, datasets, tasks, institutions) with relations (improves, evaluated-on, compared-with, based-on), extracted from paper metadata and abstracts — enabling multi-hop discovery ("which methods improve accuracy on medical NER?").

---

## 6. Topic Modeling & Trends

**Q20. What is topic modeling and which method do you use?**
> Unsupervised discovery of themes across a corpus. We use embedding-based clustering (like BERTopic): embed → reduce (UMAP) → cluster (HDBSCAN) → label topics by keywords and representative papers.

**Q21. How do you detect an emerging topic?**
> Combine publication growth slope, recent-share of topic volume, and new-author inflow; classify into emerging / growing / stable / declining.

**Q22. How do you forecast trends?**
> A lightweight growth-curve regression over yearly counts with confidence bands, clearly labeled as an estimate.

---

## 7. Research Gap Detection

**Q23. How do you detect research gaps?**
> Four signals combined: (a) sparse coverage (few papers in a topic), (b) high citation demand relative to supply, (c) missing pairwise comparisons between strongly related methods, (d) high keyword growth with low absolute volume. Each gap is scored and explained, and the LLM drafts future-work suggestions grounded in the evidence.

**Q24. Are gap suggestions reliable?**
> They are evidence-ranked hypotheses with scores and supporting papers, not claims of absolute truth — presented transparently for a researcher to judge.

---

## 8. Backend Architecture

**Q25. Describe the backend architecture.**
> FastAPI (async) with a layered design: API routers → services (NLP, embeddings, retrieval, RAG, citation, KG, topics, trends, gaps, analytics) → repositories over SQLAlchemy models → SQLite/PostgreSQL. Cross-cutting: JWT/RBAC, AES-256-GCM key encryption, rate limiting, audit logging, background task manager, event bus.

**Q26. Why FastAPI?**
> Async performance, automatic OpenAPI docs, Pydantic validation, WebSocket/SSE support for streaming chat, and a clean dependency-injection pattern.

**Q27. What is an event bus and why do you need one?**
> A pub/sub channel inside the process decoupling producers (indexing completes) from consumers (notifications, analytics refresh, audit) — the plugin/extension point of the architecture.

**Q28. How do background tasks work?**
> Long jobs (bulk indexing, corpus rebuild) run via a task manager with status tracking (`pending/running/done/failed`) and progress, so the API stays responsive and the UI can poll progress.

**Q29. How do you handle concurrency for the vector store?**
> The in-process FAISS index is guarded by a lock for writes; reads use a search-time index snapshot. Rebuilds write to a new index then atomically swap.

**Q30. Security?**
> JWT access tokens, bcrypt password hashing, role-based access control (admin/researcher/professor/student/reviewer/guest) with per-role AI limits, encrypted API keys, rate limiting per user/IP, and immutable audit logs.

---

## 9. Frontend Architecture

**Q31. Describe the frontend.**
> React + TypeScript + Vite, TailwindCSS with a premium dark glassmorphism theme, shadcn-style primitives, Framer Motion animations, TanStack Query for server state, Recharts for charts, React Flow + Cytoscape for graphs, react-hook-form + Zod for forms.

**Q32. How is state managed?**
> TanStack Query for server cache/refetch; React context for auth and toasts; local state for UI. SSE for streaming chat.

**Q33. How do the graphs render?**
> Cytoscape.js for the citation network (performance at scale, layout algorithms), a custom SVG force layout for the knowledge graph, React Flow for the RAG pipeline visualization.

---

## 10. Data, Tests & Ops

**Q34. What data did you use?**
> A realistic seeded corpus: 10,000 papers, 5,000 authors, 500 institutions, 300 journals, 55,000+ citations, 10,000 real transformer embeddings — plus realistic conversations, searches, and usage metrics.

**Q35. Are the embeddings real?**
> Yes — every paper is embedded with an actual MiniLM model at seed time; retrieval queries run the same model live.

**Q36. Testing?**
> 21 backend tests (pytest) covering auth, RBAC, semantic search, RAG grounding/citation validation, and citation-graph endpoints; frontend type-checked with `tsc --noEmit` and production-built with Vite.

**Q37. Deployment?**
> Docker multi-stage builds, docker-compose (API + frontend + optional Postgres/Redis), GitHub Actions CI (lint/test/build), Render/Vercel guides in `docs/deployment.md`.

**Q38. What is your ER model?**
> Core: papers, authors, paper_authors, institutions, journals, citations. AI: embeddings, topics, topic_papers. UX: chats, messages, collections, bookmarks, annotations, notes. Ops: users, roles, audit_logs, integrations, tasks. Full schema in `docs/database-schema.md`.

**Q39. What would you improve?**
> Train a domain-specific embedder, add a trained reranker, live arXiv/PubMed ingestion, multimodal (figures/tables) understanding, tenant isolation for multi-organization SaaS, and an on-prem LLM option.

**Q40. What did you personally learn?**
> End-to-end system design, the RAG pipeline from chunking to citation validation, graph algorithms, secure multi-role app architecture, and shipping a type-safe, tested, containerized product.

---

## 11. Rapid-Fire Quick Answers

- **Embedding dim:** 384 (MiniLM-L6-v2).
- **Vector index:** FAISS, cosine, IVF flat.
- **Auth:** JWT + bcrypt + RBAC.
- **RAG sources:** FAISS chunks + metadata filters.
- **LLM:** pluggable (OpenAI/Gemini/Claude/DeepSeek/Groq/OpenRouter/Ollama) with deterministic mock fallback.
- **Citing:** inline [n] mapped to paper cards with confidence.
- **Graphs:** Cytoscape (citations), custom SVG (KG), React Flow (pipeline).
- **API docs:** auto OpenAPI at `/docs`.

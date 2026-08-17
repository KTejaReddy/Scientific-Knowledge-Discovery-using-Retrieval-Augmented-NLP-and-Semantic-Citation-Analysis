# Interview Questions & Answers

Technical interview preparation for this project — covering systems design, ML/NLP depth, and behavioral questions. Perfect for internship/full-time interviews where you present this as your flagship project.

---

## Part 1 — System Design

**Q1. Walk me through the high-level architecture.**
> Three tiers: a React/TypeScript SPA, a FastAPI backend organized into API → service → repository layers, and a data layer of SQLite/PostgreSQL (SQLAlchemy) plus a FAISS vector index. Long jobs run through a background task manager; chat streams over SSE; auth is JWT with RBAC; API keys are encrypted at rest. Every module is independent behind a service interface, and an in-process event bus decouples producers (indexing) from consumers (notifications, analytics).

**Q2. How would you scale this to millions of papers?**
> - Move SQLite → PostgreSQL, add Redis for cache/queues (already config-supported).
> - Replace the in-process FAISS index with a distributed vector DB (Milvus/Qdrant) through the existing `VectorStore` abstraction.
> - Shard ingestion across worker processes; index asynchronously per paper with retries.
> - Add a CDN for PDFs, object storage (S3) instead of local disk.
> - Horizontal API replicas behind a load balancer; keep the vector store external so replicas share it.
> - Read replicas for analytics queries; materialize dashboard aggregates nightly.

**Q3. How does a search request flow end to end?**
> 1) Frontend posts query + filters. 2) Backend embeds the query with the same MiniLM model. 3) Hybrid retriever runs FAISS ANN + BM25 in parallel, fuses scores with filters/boosts. 4) Reranker re-scores top-k. 5) Response returns papers with similarity, citations, summaries. 6) The query and latency are recorded for audit/analytics.

**Q4. How do you stream the chat answer?**
> The RAG pipeline runs in a background task that yields token chunks over an SSE endpoint; the frontend's `useSSE` hook consumes the stream and appends tokens incrementally. Citations and the evidence panel arrive with the final message.

**Q5. How is the citation graph stored and queried at scale?**
> As an edge table `citations(from_paper_id, to_paper_id)` with indexes on both directions. Metrics like PageRank and community detection run offline in background jobs and cache results; interactive exploration queries only the local neighborhood of a selected paper (k-hops), which stays fast at any corpus size.

**Q6. How do you keep the vector index consistent with the database?**
> Writes go through a task manager: persist paper + chunks to SQL, then add vectors to the index under a lock, then commit a transaction log entry. Rebuilds build a fresh index and atomically swap it. If a job fails, the task is marked failed and can be retried idempotently.

---

## Part 2 — ML / NLP Depth

**Q7. Why sentence-transformers MiniLM over GPT embeddings?**
> It's small (80 MB), local (no API cost/latency), strong for semantic similarity, and good enough for 384-d academic abstracts; the `EmbeddingService` interface lets us swap in larger or domain-fine-tuned models without touching callers.

**Q8. How does BM25 differ from vector search, and why use both?**
> BM25 is lexical — term frequency and document length, great for exact terms, IDs, and rare symbols. Vector search captures paraphrase and conceptual similarity but can miss exact tokens. Hybrid fusion exploits both; if either fails, the other still returns results.

**Q9. How would you evaluate your retrieval?**
> Build a labeled query→relevant-paper set, compute Recall@k and NDCG@k for vector vs hybrid. Measure RAG answer quality with citation-coverage (fraction of cited chunks actually retrieved), faithfulness (claims supported by evidence), and human preference sampling.

**Q10. Explain how topic modeling works in this project.**
> Abstracts are embedded, UMAP-reduced, clustered with HDBSCAN, and topics are labeled by top keywords plus representative papers; each paper gets a topic assignment. Topic evolution is computed by grouping publications per topic per year.

**Q11. How do you detect "emerging" topics without hindsight?**
> Compute each topic's recent growth slope, absolute recency share, and author inflow. A topic is emerging when its growth is steep relative to corpus baseline while absolute volume is still low — a high-growth/low-volume signature.

**Q12. What exactly is "semantic accuracy" on your dashboard?**
> An operational metric we compute from retrieval: the mean cosine similarity between query embeddings and retrieved paper embeddings, calibrated on known-relevant anchors, plus the hit-rate from our labeled query set in tests. It's a monitoring proxy, not a ground-truth benchmark.

**Q13. How would you fine-tune an embedder for scientific text?**
> Domain-adaptation pretraining on abstracts, then contrastive fine-tuning (InfoNCE / SimCSE) using citation links as weak supervision — papers that cite each other are positive pairs. Then re-evaluate retrieval NDCG.

**Q14. What is a cross-encoder reranker and why is it better than bi-encoders?**
> A bi-encoder encodes query and doc separately (fast, precomputable). A cross-encoder attends to query+doc together (slow but far more accurate). Standard recipe: bi-encoder recall for top-100, cross-encoder precision for top-10.

---

## Part 3 — Engineering Craft

**Q15. How do you ensure the AI doesn't hallucinate?**
> 1) Prompt constrained to retrieved evidence. 2) Citation validation — every [n] must resolve to a retrieved chunk. 3) Confidence score derived from retrieval coherence. 4) Deterministic mock fallback when no LLM key is configured, so the system never silently fabricates. 5) Evidence panel lets users verify each claim.

**Q16. How is RBAC enforced?**
> Role claims in the JWT; a `require_roles(...)` dependency gates every protected route; role permissions define AI limits (e.g., queries/day), and a middleware writes an audit entry for sensitive actions. The frontend mirrors this by hiding unauthorized routes.

**Q17. How do you encrypt API keys?**
> AES-256-GCM with a key derived from the app secret (via `cryptography` Fernet). Keys are stored encrypted in the integrations table, decrypted only in memory at call time, and never returned by the API (only masked status/health).

**Q18. How do you test this application?**
> pytest with a seeded in-memory SQLite test database and TestClient: auth flows, role enforcement, hybrid search scoring, RAG grounding/citation validation, and citation-graph endpoints. Frontend: `tsc --noEmit` type checking and a production Vite build in CI. 21 backend tests pass.

**Q19. What would you do differently if you rebuilt it?**
> Start with the vector store abstraction earlier, use a message queue (Redis Streams) instead of an in-process bus for cross-node jobs, and add end-to-end tracing (OpenTelemetry) from the start — observability was bolted on rather than designed in.

**Q20. How did you make it feel "enterprise"?**
> Role-specific dashboards, audit logs, rate limits, encrypted secrets, background jobs with progress, notifications, empty/loading/skeleton states everywhere, pagination/sorting/filtering/export on every table, and a consistent dark glassmorphism design system.

---

## Part 4 — Behavioral

**Q21. Tell me about a hard bug you fixed.**
> Example: numpy `np.int64` values broke SQLite foreign-key binding during seeding — the driver couldn't match them against referenced rows, failing inserts nondeterministically on the third paper. I reproduced it in isolation, bisected to the type mismatch, and fixed it with explicit `int()` casts. Lesson: cross-library type contracts matter, and reproduce before you fix.

**Q22. How did you divide the work / work as a team?**
> Modules were designed with stable interfaces (service layer, schemas) so each person owned a vertical slice (search, RAG, graphs, analytics) and integrated via the event bus and shared schemas. Weekly integration checkpoints.

**Q23. What are you most proud of?**
> The end-to-end RAG pipeline that cites its sources and validates them, plus the citation graph analytics — it transforms a database dump into a discovery tool.

**Q24. What's your biggest weakness / what would you improve?**
> Early on I over-engineered configuration before validating core retrieval. I'd fix retrieval quality evaluation first, then scale infrastructure. Also, I'd add live arXiv ingestion to keep the corpus fresh.

---

## Part 5 — Whiteboard Drills

**Q25. Design a RAG system for legal documents. (Whiteboard)**
> 1) Ingest: parse, de-dup, chunk with section structure. 2) Index: hybrid (vector + BM25) with metadata facets (jurisdiction, date, statute). 3) Retrieve with filter pre-pass. 4) Rerank with a cross-encoder. 5) Generate with strict citation to retrieved passages. 6) Evaluate with a labeled QA set; iterate on chunk size and reranker. This maps 1:1 onto our paper pipeline.

**Q26. Given 10M papers, how do you find "influential but under-cited recent" papers?**
> Combine PageRank (influence) with recency normalization and citation velocity (citations per year since publication), then rank by velocity-per-PageRank deviation — finds rising stars before raw counts catch up. This is exactly the "rising" classifier in our trend engine.

**Q27. Write the hybrid score formula.**
> `score = w1 * cosine(q, doc) + w2 * bm25(q, doc) + w3 * recency_boost + w4 * citation_boost`, with `w1+w2 = 0.8` normalized and metadata filters applied as hard constraints before scoring.

---

## Part 6 — Quick Stumpers

- **What's the dimensionality and model of your embeddings?** 384, `all-MiniLM-L6-v2`.
- **FAISS index type?** IVF with cosine metric; exact search available for small corpora.
- **How long did seeding take?** ~3 minutes for 10k papers with real embeddings.
- **How many backend tests?** 21 passing (auth, search, RAG, graph).
- **Frontend build size?** ~500 KB gzipped.
- **How do you export a literature review?** Server-side Markdown → DOCX/PDF via python-docx/reportlab; frontend triggers download.
- **What does the mock LLM do?** Deterministically composes extractive, citation-validated answers from retrieved chunks — no external calls needed.
- **Auth token lifetime?** Configurable; refresh flow included.

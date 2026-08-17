# Future Scope

A strategic roadmap for evolving this project from a final-year platform into a production commercial research intelligence product.

---

## 1. Immediate (1–3 months)

### Live Literature Ingestion
- Scheduled background jobs pulling from **arXiv, PubMed, Semantic Scholar, Crossref** (APIs already integrated) — new papers flow in automatically with dedup by DOI.
- Incremental embedding: only new/changed papers get embedded and upserted into the vector store.

### Retrieval Quality Program
- Build a **labeled query→relevant-paper evaluation set** (200–500 queries) with NDCG@k / Recall@k.
- **Train/swap a cross-encoder reranker** on citation-derived positive pairs.
- **Domain-adapt the embedder** (contrastive fine-tuning with citation supervision).
- A/B test chunk sizes and hybrid weights; surface results on the dashboard.

### Production Hardening
- Move to **PostgreSQL + Redis + Milvus/Qdrant** (abstractions already in place).
- **OpenTelemetry tracing** + structured log aggregation.
- Async worker pool (Celery/RQ or FastAPI BackgroundTasks on a queue) for ingestion, embedding, and analytics jobs.
- **Multi-tenant isolation** (org-scoped data, quota enforcement) for SaaS.

## 2. Medium-Term (3–9 months)

### Multimodal Papers
- Parse and embed **figures, tables, and equations** (table extraction, image captioning); allow "search within Figure 3" retrieval.
- LaTeX formula ingestion and semantic search over math.

### Reasoning & Citations
- **Evidence-graded answers**: mark each claim as Supported / Partially / Unsupported with the exact passage.
- **Contradiction detection**: flag papers whose findings conflict, surfaced in comparison and gap views.
- **GPT-4-class reasoning agents** for literature reviews that plan sections, gather evidence per section, and cite inline.

### Knowledge Graph Expansion
- **LLM-assisted entity & relation extraction** from full text (not just abstracts) with human-in-the-loop verification.
- Graph neural network link prediction: "likely to cite" / "likely co-authorship" recommendations.
- Multi-hop question answering over the KG + papers ("Which institutions evaluate method X on task Y?").

### Collaboration
- Real-time **shared workspaces** (notes, collections, reviews) with presence and commenting.
- **Reviewer workflows**: assign papers, annotation review queues, review reports.
- Export integrations: **BibTeX, Zotero sync, Overleaf** drop-in.

## 3. Long-Term (1–2 years)

### Predictive Science
- **Emerging-topic forecasting** with temporal models (Prophet/Seq2Seq) and uncertainty bands.
- **Research-gap recommendation engine**: personalized gap suggestions per researcher profile.
- "What if" scenario analysis on citation dynamics.

### Enterprise & Monetization
- Self-hosted / **on-prem LLM** (Ollama/vLLM) for data-sensitive organizations.
- SSO (SAML/OIDC), audit export for compliance, SLAs, usage-based billing.
- White-label deployments for university libraries and R&D teams.
- Mobile companion app (read, annotate, chat on the go).

### Community Data
- User-contributed corrections, paper ratings, and open peer-review notes.
- Federated ingestion connectors (Dataverse, OpenAlex, institutional repositories).
- Public leaderboards for retrieval quality across domains.

---

## 4. Research Directions (for papers)

- *Citation-supervised contrastive embeddings for scientific text* — a concrete, publishable contribution.
- *Graph-aware RAG: injecting citation graph features into retrieval ranking*.
- *Gap detection as weak-supervision for research suggestion generation*.
- *Faithfulness metrics for grounded scientific summarization* (cite-coverage × claim-support).

---

## 5. How the Codebase Is Ready for All of This

| Future need | Existing seam |
|---|---|
| New embedder / reranker | `EmbeddingService` / `RetrievalService` interfaces |
| Distributed vector DB | `VectorStore` abstraction (FAISS → Milvus/Chroma) |
| Live ingestion | Integrations service + background task manager + event bus |
| PostgreSQL / Redis | Config-driven `DATABASE_URL` / cache + queue placeholders |
| Multi-tenant | RBAC models + per-role quotas already present |
| Observability | Structured logging, audit logs, task status endpoints |
| Export formats | Export service (Markdown/DOCX/PDF/BibTeX ready to extend) |

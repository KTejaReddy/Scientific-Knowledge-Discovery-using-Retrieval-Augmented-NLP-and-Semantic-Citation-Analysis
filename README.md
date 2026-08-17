# SciLens — Scientific Knowledge Discovery using Retrieval-Augmented NLP and Semantic Citation Analysis

> **Enterprise AI Research Intelligence Platform** — a B.Tech CSE final-year major project
> that behaves like a commercial research platform (Semantic Scholar / Elicit / Scite.ai /
> Connected Papers / ResearchRabbit / Perplexity-class).

SciLens lets researchers upload papers, crawl repositories, build semantic indexes, run
retrieval-augmented search and chat, visualize citation networks and knowledge graphs,
discover topics and trends, detect research gaps, compare papers and generate structured
literature reviews — over a corpus of **10,000+ papers, 5,000 authors, 500 institutions,
300 journals, 100 topics and 55,000 citation edges**.

---

## ✨ What's inside

| Layer | Highlights |
|---|---|
| **Frontend** (React 18 + Vite + TS + Tailwind + shadcn-style UI) | 26 modules: dashboard, semantic search, streaming RAG assistant, citation explorer (cytoscape), knowledge graph, topics, trends, gaps, comparison, literature review, timeline, author/institution/journal analytics, vector explorer, bookmarks, collections, annotations, integrations, audit logs, admin, workspace, settings — all with skeletons, empty states, toasts, pagination, filters, exports |
| **Backend** (FastAPI + SQLAlchemy + JWT/RBAC) | 60+ REST endpoints, SSE streaming chat, WebSocket task stream, background job manager, role-based AI rate limits, encrypted API keys, audit logs |
| **NLP Engine** | Cleaning, sentence splitting, chunking, keyword/cue mining — spaCy/NLTK-ready |
| **Embedding Engine** | Sentence-Transformers (MiniLM, 384-d) with automatic TF-IDF-hashed fallback (2048-d) — works offline out of the box |
| **RAG Engine** | Hybrid retrieval (60% vector + 40% lexical) → citation-boosted reranking → prompt builder → LLM (OpenAI/Gemini/Claude/Groq/DeepSeek/OpenRouter/Ollama) or a **grounded local template engine** → citation validation |
| **Citation Engine** | NetworkX: PageRank influence, modularity communities, ego graphs, shortest citation paths, co-citation, bibliographic coupling |
| **Knowledge Graph** | Typed nodes (paper/author/institution/topic/method/dataset) + typed relations (authored_by, based_on, uses, evaluated_on, extends, compared_with) |
| **Analytics Engine** | Dashboards, rankings, H-index, forecasts (linear regression), emerging-topic detection, gap mining |
| **Data** | Deterministic corpus generator: 10k papers / 5k authors / 500 institutions / 300 journals / 55k citations / real embeddings |

## 🚀 Quick start (dev)

```bash
# 1. Backend (Python 3.10+)
cd backend
pip install -r requirements.txt
python -m app.seed.generate --small     # 500 papers for a quick smoke test (omit for 10k)
python run.py                           # API on http://localhost:8000

# 2. Frontend (Node 18+)
cd frontend
npm install
npm run dev                             # UI on http://localhost:5173
```

Sign in with the seeded admin: **admin@scilens.ai / admin123**

> Optional: `pip install -r requirements-ml.txt` unlocks sentence-transformer embeddings,
> PyMuPDF/pdfplumber PDF parsing and DOCX/PDF review export. The platform degrades
> gracefully without them.

## 🐳 Docker

```bash
docker compose up --build        # UI :8080 · API :8000 · Postgres + Redis
```

## 📚 Documentation

| Doc | What it covers |
|---|---|
| [docs/architecture.md](docs/architecture.md) | Layered architecture, module registry, patterns |
| [docs/system-architecture.md](docs/system-architecture.md) | Mermaid system/ER/flow diagrams |
| [docs/setup.md](docs/setup.md) | Step-by-step local + production setup |
| [docs/deployment.md](docs/deployment.md) | Render/Vercel/Docker/CI deployment |
| [docs/api.md](docs/api.md) | Full REST API reference |
| [docs/ai-pipeline.md](docs/ai-pipeline.md) | The RAG + indexing pipeline end-to-end |
| [docs/database-schema.md](docs/database-schema.md) | ER diagram + table dictionary |
| [docs/sequence-diagrams.md](docs/sequence-diagrams.md) | Auth, search, chat, tasks flows |
| [docs/testing.md](docs/testing.md) | Test strategy, running tests, coverage |
| [docs/training-guide.md](docs/training-guide.md) | Fine-tuning & upgrading models |
| [docs/folder-structure.md](docs/folder-structure.md) | Repository map |
| [docs/project-explanation.md](docs/project-explanation.md) | The "explain the project" document |
| [docs/presentation-guide.md](docs/presentation-guide.md) | Demo script + slide deck outline |
| [docs/viva-questions.md](docs/viva-questions.md) | 60+ viva Q&A |
| [docs/interview-questions.md](docs/interview-questions.md) | Interview prep |
| [docs/future-scope.md](docs/future-scope.md) | Roadmap & extensions |

## 🧪 Tests

```bash
cd backend && python -m pytest tests/ -q      # 21 integration tests (auth, RBAC, search, RAG, graphs…)
cd frontend && npm run typecheck && npm run build
```

## 🔐 Security

- JWT (HS256) access tokens, PBKDF2-HMAC-SHA256 password hashing
- RBAC across 6 roles (admin, professor, researcher, reviewer, student, guest)
- Per-role AI rate limiting (10–120 req/min), Fernet-encrypted API keys at rest
- Audit log for every security-sensitive action
- Grounded RAG with citation validation to prevent hallucination

## 🧱 Tech stack

React · TypeScript · Vite · TailwindCSS · Framer Motion · TanStack Query · React Hook Form ·
Zod · Recharts · React Flow · Cytoscape.js · FastAPI · SQLAlchemy · Alembic · JWT ·
WebSockets · Sentence-Transformers · scikit-learn · NetworkX · ChromaDB/FAISS (abstracted)
· PostgreSQL / SQLite · Redis · Docker · GitHub Actions · Render · Vercel

## 📄 License

Academic project — free to use and extend for research and education.

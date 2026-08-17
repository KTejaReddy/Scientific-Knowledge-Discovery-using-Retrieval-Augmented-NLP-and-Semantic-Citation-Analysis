# Setup Guide

## Prerequisites

- Python 3.10+ (3.12 recommended)
- Node.js 18+ (20 recommended)
- (Optional) Docker for the full-stack deployment

## 1. Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate     Linux/mac: source .venv/bin/activate
pip install -r requirements.txt

# Optional heavy ML stack (real transformer embeddings, PDF parsing, DOCX/PDF export)
pip install -r requirements-ml.txt
```

Configure `.env` (copy from `.env.example`):

```ini
SECRET_KEY=generate-a-long-random-string
DATABASE_URL=sqlite:///./scilens.db      # dev
# DATABASE_URL=postgresql+psycopg2://user:pass@localhost:5432/scilens   # prod
VECTOR_BACKEND=numpy                     # numpy | faiss | chromadb
LLM_PROVIDER=auto                        # auto | openai | gemini | anthropic | ...
```

### Seed the corpus

```bash
python -m app.seed.generate --small      # 500 papers — quick smoke test
python -m app.seed.generate              # full 10,000-paper corpus (~3 min)
```

The generator is deterministic (seed 42): papers, authors, institutions, journals,
topics, 55k citations, chunks, summaries, contributions, trend signals and real
embeddings, persisted to `scilens.db` + `data/vectors/papers.npy`.

### Run the API

```bash
python run.py            # http://localhost:8000 · /docs for Swagger UI
```

Default admin is created on first boot: **admin@scilens.ai / admin123**.

## 2. Frontend

```bash
cd frontend
npm install
npm run dev              # http://localhost:5173 (proxies /api → :8000)
```

Production build + preview:

```bash
npm run build            # tsc + vite → frontend/dist (served by FastAPI automatically)
npm run preview
```

## 3. Verify

```bash
curl http://localhost:8000/api/health
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@scilens.ai","password":"admin123"}'
```

## 4. Connect an LLM (optional but recommended)

Open **Integrations** in the UI (or `POST /api/v1/integrations`) and add an OpenAI /
Gemini / Groq / DeepSeek / OpenRouter key — RAG chat then uses the provider. Without a
key, answers come from the built-in grounded template engine (still cited, still
hallucination-resistant, clearly labelled).

## 5. Troubleshooting

| Problem | Fix |
|---|---|
| `index ix_papers_year already exists` | Delete `backend/scilens.db*` and re-seed (fresh seeds rebuild schema) |
| 422 on PDF upload | Install `requirements-ml.txt` (PyMuPDF/pdfplumber) |
| Chat answers say "no LLM configured" | Expected without a key — add one in Integrations |
| Slow search | Lower `page_size`; install FAISS (`pip install faiss-cpu`) and set `VECTOR_BACKEND=faiss` |

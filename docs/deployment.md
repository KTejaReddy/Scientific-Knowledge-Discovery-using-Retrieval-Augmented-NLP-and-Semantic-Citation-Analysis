# Deployment Guide

## Option A — Docker Compose (single host, recommended for a demo/VPS)

```bash
# .env  →  SECRET_KEY=…, ENCRYPTION_KEY=…, ADMIN_PASSWORD=…
docker compose up --build -d
```

- Frontend (nginx) → `:8080`, API → `:8000`, Postgres 16 + Redis 7 managed by compose.
- API keys and secrets come from environment variables.
- Corpus data persists in the `scilens_data` volume. Seed inside the container:

```bash
docker compose exec backend python -m app.seed.generate --small
```

## Option B — Render (backend) + Vercel (frontend)

### Backend (Render Web Service)

1. New Web Service → repo → root dir `backend`, build `pip install -r requirements.txt`,
   start `uvicorn app.main:app --host 0.0.0.0 --port 10000`.
2. Add a managed **PostgreSQL** instance and set:
   - `DATABASE_URL` = its internal URL (psycopg2)
   - `SECRET_KEY`, `ENCRYPTION_KEY` (run `python -c "import secrets;print(secrets.token_hex(32))"`)
   - `CORS_ORIGINS` = the Vercel domain
   - `ENV=production`
3. One-off job: `python -m app.seed.generate --small` (or full 10k) to seed Postgres.

### Frontend (Vercel)

1. Import repo → framework **Vite** → root dir `frontend`, build `npm run build`,
   output `dist`.
2. Vercel serves the SPA; add a **rewrite** so `/api/*` and `/ws/*` proxy to the Render URL
   (in `vercel.json`):

```json
{
  "rewrites": [
    { "source": "/api/:path*", "destination": "https://<render-host>/api/:path*" },
    { "source": "/ws/:path*", "destination": "https://<render-host>/ws/:path*" },
    { "source": "/(.*)", "destination": "/index.html" }
  ]
}
```

## Option C — CI/CD (GitHub Actions)

`.github/workflows/ci.yml` runs:

- **Backend job** — install, compile-check, small seed, `pytest`.
- **Frontend job** — `npm ci`, `tsc --noEmit`, `vite build`.
- **Deploy job** (on `main`) — triggers Render deploys via the Render API (secrets
  `RENDER_API_KEY`, `RENDER_BACKEND_SERVICE_ID`, `RENDER_FRONTEND_SERVICE_ID`).

## Production checklist

- [ ] `SECRET_KEY` / `ENCRYPTION_KEY` are long random values, never committed
- [ ] `ENV=production`, `DEBUG=False`, `RATE_LIMIT_ENABLED=true`
- [ ] HTTPS everywhere (nginx/Vercel terminate TLS)
- [ ] Backups: Postgres dumps + `data/vectors/` volume snapshots
- [ ] Swap the in-memory rate limiter for Redis (`REDIS_URL`) under high load
- [ ] Monitor `/api/health` and the audit log

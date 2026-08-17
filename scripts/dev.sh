#!/usr/bin/env bash
# ============================================================
# SciLens — one-command developer bootstrap
#   ./scripts/dev.sh          install + seed (small) + run both servers
#   ./scripts/dev.sh --full   seed the full 10k corpus instead
# ============================================================
set -euo pipefail
cd "$(dirname "$0")/.."

MODE="${1:-small}"

echo "==> Installing backend dependencies"
python -m pip install -r backend/requirements.txt

echo "==> Installing frontend dependencies"
(cd frontend && npm install --no-audit --no-fund)

echo "==> Seeding corpus ($MODE)"
(cd backend && python -m app.seed.generate $([ "$MODE" = "full" ] && echo "" || echo "--small"))

echo "==> Starting backend on :8000"
(cd backend && python run.py --port 8000) &
BACKEND_PID=$!

echo "==> Starting frontend on :5173"
(cd frontend && npm run dev) &
FRONTEND_PID=$!

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true" EXIT
wait

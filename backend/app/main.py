"""SciLens FastAPI application.

Boots the database schema, ensures the default admin account, seeds a small
corpus when ``SEED_ON_STARTUP`` is set, starts the background task manager,
mounts the API router, the WebSocket task stream and (when a frontend build
exists) serves the static SPA.
"""
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.websockets import WebSocket, WebSocketDisconnect

from app.core.config import get_settings
from app.core.logging import setup_logging
from app.core.security import hash_password
from app.core.tasks import task_manager
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models.user import User
from app.services.vector_store import get_vector_store

settings = get_settings()
setup_logging()

log = logging.getLogger("scilens")


def _ensure_default_admin() -> None:
    db = SessionLocal()
    try:
        email = settings.DEFAULT_ADMIN_EMAIL.lower()
        if db.query(User).filter(User.email == email).first() is None:
            db.add(
                User(
                    email=email,
                    password_hash=hash_password(settings.DEFAULT_ADMIN_PASSWORD),
                    full_name="Platform Administrator",
                    role="admin",
                    ai_limits={"requests_per_minute": 120},
                )
            )
            db.commit()
            log.info("Default admin created: %s / %s", email, settings.DEFAULT_ADMIN_PASSWORD)
    finally:
        db.close()


def _warm_vector_store() -> None:
    store = get_vector_store()
    if store.count() == 0:
        log.info("Vector store empty — run `python -m app.seed.generate` to build the corpus.")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(engine)
    _ensure_default_admin()
    _warm_vector_store()
    task_manager.start()
    if settings.SEED_ON_STARTUP:
        from app.seed.generate import generate

        try:
            generate(papers_count=500 if settings.ENV != "production" else 10000, fresh=False, verbose=False)
        except Exception as exc:  # pragma: no cover
            log.exception("Startup seed failed: %s", exc)
    yield
    await task_manager.stop()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description=(
        "Enterprise AI Research Intelligence Platform — semantic search, RAG assistant, "
        "citation networks, knowledge graphs, topic modeling, trend analysis, research "
        "gap detection and literature review generation."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def http_exception_handler(_request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.VERSION,
        "environment": settings.ENV,
        "vector_backend": get_vector_store().backend_name(),
    }


@app.websocket("/api/v1/ws/tasks")
async def task_ws(websocket: WebSocket):
    await websocket.accept()
    task_manager.clients.add(websocket)
    try:
        while True:
            await websocket.receive_text()  # keep-alive ping
    except WebSocketDisconnect:
        task_manager.clients.discard(websocket)
    except Exception:
        task_manager.clients.discard(websocket)


from app.api.router import api_router  # noqa: E402

app.include_router(api_router)

# Serve the built frontend (optional — dev mode uses Vite on :5173).
_frontend_dist = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"
if _frontend_dist.exists():
    app.mount("/assets", StaticFiles(directory=_frontend_dist / "assets"), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def spa(full_path: str):
        file = _frontend_dist / full_path
        if full_path and file.exists() and file.is_file():
            return FileResponse(file)
        return FileResponse(_frontend_dist / "index.html")

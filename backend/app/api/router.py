"""Aggregates all v1 routers under ``/api/v1``."""
from fastapi import APIRouter

from app.api import (
    admin,
    analytics,
    auth,
    chat,
    export,
    graph,
    integrations,
    intelligence,
    papers,
    search,
    vector,
    workspace,
)

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(papers.router)
api_router.include_router(search.router)
api_router.include_router(chat.router)
api_router.include_router(graph.router)
api_router.include_router(analytics.router)
api_router.include_router(intelligence.router)
api_router.include_router(workspace.router)
api_router.include_router(integrations.router)
api_router.include_router(admin.router)
api_router.include_router(vector.router)
api_router.include_router(export.router)

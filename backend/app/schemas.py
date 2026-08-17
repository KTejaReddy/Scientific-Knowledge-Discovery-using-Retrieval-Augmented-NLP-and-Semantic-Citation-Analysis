"""Pydantic schemas for request validation."""
from typing import Any, Optional

from pydantic import BaseModel, EmailStr, Field


# --------------------------------------------------------------------------- #
# Auth
# --------------------------------------------------------------------------- #
class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    full_name: str = Field(min_length=2, max_length=200)
    role: str = "researcher"
    institution_id: Optional[int] = None
    orcid: str = ""


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str = Field(min_length=6)


# --------------------------------------------------------------------------- #
# Papers
# --------------------------------------------------------------------------- #
class PaperCreate(BaseModel):
    title: str = Field(min_length=3, max_length=500)
    abstract: str = ""
    doi: str = ""
    year: int = Field(ge=1900, le=2100)
    language: str = "en"
    keywords: list[str] = []
    venue_type: str = "journal"
    journal: Optional[str] = None
    conference: str = ""
    authors: list[str] = []
    topic: Optional[str] = None
    references: list[str] = []


class SearchFilters(BaseModel):
    year_from: Optional[int] = None
    year_to: Optional[int] = None
    topic_id: Optional[int] = None
    journal_id: Optional[int] = None
    language: Optional[str] = None
    venue_type: Optional[str] = None
    min_citations: Optional[int] = None
    author: Optional[str] = None


class SemanticSearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=500)
    mode: str = "hybrid"
    filters: SearchFilters = SearchFilters()
    page: int = Field(ge=1, default=1)
    page_size: int = Field(ge=1, le=50, default=10)


# --------------------------------------------------------------------------- #
# Chat / RAG
# --------------------------------------------------------------------------- #
class ChatRequest(BaseModel):
    session_id: Optional[int] = None
    message: str = Field(min_length=1, max_length=2000)
    model: str = "auto"


class ChatCreateRequest(BaseModel):
    title: str = "New conversation"


# --------------------------------------------------------------------------- #
# Workspace
# --------------------------------------------------------------------------- #
class NoteCreate(BaseModel):
    title: str = "Untitled note"
    content: str = ""
    tags: list[str] = []
    pinned: bool = False


class CollectionCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str = ""
    paper_ids: list[int] = []


class AnnotationCreate(BaseModel):
    paper_id: int
    quote: str = ""
    note: str = ""
    color: str = "#f59e0b"
    position: dict[str, Any] = {}


class TaskItemCreate(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    priority: str = "medium"
    due: Optional[str] = None
    project: str = "Research"


class MindMapCreate(BaseModel):
    title: str = "Untitled mind map"
    nodes: list[Any] = []
    edges: list[Any] = []


# --------------------------------------------------------------------------- #
# Integrations
# --------------------------------------------------------------------------- #
class IntegrationSave(BaseModel):
    provider: str
    api_key: str = ""
    base_url: str = ""
    enabled: bool = True


class IntegrationTest(BaseModel):
    provider: str
    api_key: str = ""
    base_url: str = ""


# --------------------------------------------------------------------------- #
# Reviews / tasks / admin
# --------------------------------------------------------------------------- #
class ReviewRequest(BaseModel):
    scope: str = Field(min_length=2, max_length=300)
    focus: str = ""
    n_papers: int = Field(ge=5, le=50, default=20)


class TaskCreate(BaseModel):
    type: str
    payload: dict[str, Any] = {}


class RoleUpdate(BaseModel):
    role: str

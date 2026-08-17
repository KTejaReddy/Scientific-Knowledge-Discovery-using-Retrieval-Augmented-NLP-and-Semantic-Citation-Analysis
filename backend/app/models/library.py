"""Core research library models: institutions, journals, authors, papers,
topics, citations, chunks and embedding bookkeeping."""
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, utcnow


class Institution(Base):
    __tablename__ = "institutions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), index=True)
    country: Mapped[str] = mapped_column(String(100), default="")
    city: Mapped[str] = mapped_column(String(100), default="")
    type: Mapped[str] = mapped_column(String(50), default="university")  # university|lab|company|ngo
    founded_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    website: Mapped[str] = mapped_column(String(255), default="")
    description: Mapped[str] = mapped_column(Text, default="")

    def public(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "country": self.country,
            "city": self.city,
            "type": self.type,
            "founded_year": self.founded_year,
            "website": self.website,
            "description": self.description,
        }


class Journal(Base):
    __tablename__ = "journals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), index=True)
    publisher: Mapped[str] = mapped_column(String(255), default="")
    issn: Mapped[str] = mapped_column(String(32), default="")
    impact_factor: Mapped[float] = mapped_column(Float, default=0.0)
    field: Mapped[str] = mapped_column(String(100), default="")

    def public(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "publisher": self.publisher,
            "issn": self.issn,
            "impact_factor": self.impact_factor,
            "field": self.field,
        }


class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), index=True)
    affiliation: Mapped[str] = mapped_column(String(255), default="")
    institution_id: Mapped[int | None] = mapped_column(ForeignKey("institutions.id"), nullable=True)
    orcid: Mapped[str] = mapped_column(String(32), default="")
    h_index: Mapped[int] = mapped_column(Integer, default=0)
    citation_count: Mapped[int] = mapped_column(Integer, default=0)
    research_areas: Mapped[list] = mapped_column(JSON, default=list)
    homepage: Mapped[str] = mapped_column(String(255), default="")

    def public(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "affiliation": self.affiliation,
            "institution_id": self.institution_id,
            "orcid": self.orcid,
            "h_index": self.h_index,
            "citation_count": self.citation_count,
            "research_areas": self.research_areas or [],
            "homepage": self.homepage,
        }


class Topic(Base):
    __tablename__ = "topics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), index=True)
    area: Mapped[str] = mapped_column(String(100), default="")
    keywords: Mapped[list] = mapped_column(JSON, default=list)
    color: Mapped[str] = mapped_column(String(16), default="#6366f1")
    paper_count: Mapped[int] = mapped_column(Integer, default=0)
    avg_year: Mapped[float] = mapped_column(Float, default=2022.0)
    growth_rate: Mapped[float] = mapped_column(Float, default=0.0)
    is_emerging: Mapped[bool] = mapped_column(Boolean, default=False)

    def public(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "area": self.area,
            "keywords": self.keywords or [],
            "color": self.color,
            "paper_count": self.paper_count,
            "avg_year": self.avg_year,
            "growth_rate": self.growth_rate,
            "is_emerging": self.is_emerging,
        }


class Paper(Base):
    __tablename__ = "papers"
    __table_args__ = (
        Index("ix_papers_year", "year"),
        Index("ix_papers_citations", "citation_count"),
        Index("ix_papers_topic", "topic_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(512), index=True)
    abstract: Mapped[str] = mapped_column(Text, default="")
    doi: Mapped[str] = mapped_column(String(255), default="")
    year: Mapped[int] = mapped_column(Integer, default=2024)
    language: Mapped[str] = mapped_column(String(16), default="en")
    keywords: Mapped[list] = mapped_column(JSON, default=list)
    venue_type: Mapped[str] = mapped_column(String(16), default="journal")  # journal|conference|preprint
    journal_id: Mapped[int | None] = mapped_column(ForeignKey("journals.id"), nullable=True)
    conference: Mapped[str] = mapped_column(String(255), default="")
    volume: Mapped[str] = mapped_column(String(32), default="")
    pages: Mapped[str] = mapped_column(String(32), default="")
    citation_count: Mapped[int] = mapped_column(Integer, default=0)
    reference_count: Mapped[int] = mapped_column(Integer, default=0)
    download_count: Mapped[int] = mapped_column(Integer, default=0)
    summary: Mapped[str] = mapped_column(Text, default="")
    key_contributions: Mapped[list] = mapped_column(JSON, default=list)
    topic_id: Mapped[int | None] = mapped_column(ForeignKey("topics.id"), nullable=True)
    chunk_count: Mapped[int] = mapped_column(Integer, default=0)
    embedding_status: Mapped[str] = mapped_column(String(16), default="none")  # none|pending|done
    source: Mapped[str] = mapped_column(String(32), default="upload")  # upload|crossref|arxiv|seed|api
    pdf_path: Mapped[str] = mapped_column(String(512), default="")
    uploaded_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    def public(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "abstract": self.abstract,
            "doi": self.doi,
            "year": self.year,
            "language": self.language,
            "keywords": self.keywords or [],
            "venue_type": self.venue_type,
            "conference": self.conference,
            "volume": self.volume,
            "pages": self.pages,
            "citation_count": self.citation_count,
            "reference_count": self.reference_count,
            "download_count": self.download_count,
            "summary": self.summary,
            "key_contributions": self.key_contributions or [],
            "topic_id": self.topic_id,
            "chunk_count": self.chunk_count,
            "embedding_status": self.embedding_status,
            "source": self.source,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class PaperAuthor(Base):
    __tablename__ = "paper_authors"
    __table_args__ = (UniqueConstraint("paper_id", "author_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    paper_id: Mapped[int] = mapped_column(ForeignKey("papers.id", ondelete="CASCADE"), index=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id", ondelete="CASCADE"), index=True)
    position: Mapped[int] = mapped_column(Integer, default=0)


class Citation(Base):
    __tablename__ = "citations"
    __table_args__ = (
        UniqueConstraint("paper_id", "cited_paper_id"),
        Index("ix_citations_cited", "cited_paper_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    paper_id: Mapped[int] = mapped_column(ForeignKey("papers.id", ondelete="CASCADE"), index=True)
    cited_paper_id: Mapped[int] = mapped_column(ForeignKey("papers.id", ondelete="CASCADE"), index=True)
    context: Mapped[str] = mapped_column(Text, default="")
    intent: Mapped[str] = mapped_column(String(32), default="background")  # background|method|compare|extend


class Chunk(Base):
    __tablename__ = "chunks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    paper_id: Mapped[int] = mapped_column(ForeignKey("papers.id", ondelete="CASCADE"), index=True)
    idx: Mapped[int] = mapped_column(Integer, default=0)
    text: Mapped[str] = mapped_column(Text, default="")
    tokens: Mapped[int] = mapped_column(Integer, default=0)


class EmbeddingRecord(Base):
    __tablename__ = "embedding_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    paper_id: Mapped[int] = mapped_column(ForeignKey("papers.id", ondelete="CASCADE"), unique=True, index=True)
    model: Mapped[str] = mapped_column(String(128), default="tfidf-hash-2048")
    dim: Mapped[int] = mapped_column(Integer, default=2048)
    status: Mapped[str] = mapped_column(String(16), default="done")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

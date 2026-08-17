"""User model + role constants + per-role AI limits."""
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, utcnow

ROLES = ["admin", "researcher", "professor", "student", "reviewer", "guest"]

ROLE_DISPLAY = {
    "admin": "Administrator",
    "researcher": "Researcher",
    "professor": "Professor",
    "student": "Student",
    "reviewer": "Reviewer",
    "guest": "Guest",
}

# Per-role AI limits (requests / minute) — enforced by the rate limiter.
ROLE_AI_LIMITS = {
    "admin": 120,
    "professor": 60,
    "researcher": 60,
    "reviewer": 40,
    "student": 30,
    "guest": 10,
}


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(32), default="researcher", index=True)
    orcid: Mapped[str | None] = mapped_column(String(32), nullable=True)
    institution_id: Mapped[int | None] = mapped_column(ForeignKey("institutions.id"), nullable=True)
    avatar: Mapped[str | None] = mapped_column(String(255), nullable=True)
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    ai_limits: Mapped[dict] = mapped_column(JSON, default=dict)
    last_login: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    def public(self) -> dict:
        return {
            "id": self.id,
            "email": self.email,
            "full_name": self.full_name,
            "role": self.role,
            "role_display": ROLE_DISPLAY.get(self.role, self.role),
            "orcid": self.orcid,
            "institution_id": self.institution_id,
            "avatar": self.avatar,
            "bio": self.bio,
            "is_active": self.is_active,
            "ai_limits": self.ai_limits or {},
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

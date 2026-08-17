"""Model registry — importing this module registers every table on ``Base``."""
from app.db.base import Base
from app.models.user import User  # noqa: F401
from app.models.library import (  # noqa: F401
    Author,
    Chunk,
    Citation,
    EmbeddingRecord,
    Institution,
    Journal,
    Paper,
    PaperAuthor,
    Topic,
)
from app.models.workspace import (  # noqa: F401
    Annotation,
    Bookmark,
    ChatMessage,
    ChatSession,
    Collection,
    MindMap,
    Note,
    Review,
    TaskItem,
)
from app.models.analytics import (  # noqa: F401
    AuditLog,
    Integration,
    Notification,
    ResearchGap,
    SearchLog,
    Task,
    TrendSignal,
)

"""Logging configuration + audit log helper."""
import logging
from typing import Any

from app.models.analytics import AuditLog

LOG_FORMAT = "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"


def setup_logging(level: int = logging.INFO) -> None:
    logging.basicConfig(level=level, format=LOG_FORMAT)


def audit(
    db,
    user_id: int | None,
    action: str,
    resource: str = "",
    resource_id: str = "",
    details: dict[str, Any] | None = None,
    ip: str = "",
) -> None:
    """Persist an audit log entry. Never raises."""
    try:
        db.add(
            AuditLog(
                user_id=user_id,
                action=action,
                resource=resource,
                resource_id=str(resource_id)[:64],
                details=details or {},
                ip=ip,
            )
        )
        db.commit()
    except Exception:  # pragma: no cover
        db.rollback()
        logging.getLogger("audit").exception("Failed to write audit log")

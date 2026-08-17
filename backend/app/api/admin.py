"""Admin-only endpoints: user management, role changes and audit logs."""
import math

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session

from app.core.deps import require_roles
from app.core.logging import audit
from app.db.session import get_db
from app.models.analytics import AuditLog
from app.models.user import ROLES, ROLE_AI_LIMITS, User

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_roles("admin"))])


@router.get("/users")
def users(
    page: int = 1,
    page_size: int = 20,
    q: str = "",
    role: str = "",
    db: Session = Depends(get_db),
):
    query = db.query(User)
    if q:
        query = query.filter((User.email.ilike(f"%{q}%")) | (User.full_name.ilike(f"%{q}%")))
    if role:
        query = query.filter(User.role == role)
    total = query.count()
    pages = max(1, math.ceil(total / page_size))
    items = query.order_by(User.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return {
        "items": [u.public() for u in items],
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": pages,
        "roles": [
            {"key": r, "label": r.title(), "limit": ROLE_AI_LIMITS.get(r, 30)}
            for r in ROLES
        ],
    }


@router.put("/users/{user_id}/role")
def set_role(
    user_id: int,
    request: Request,
    role: str = Query(...),
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    if role not in ROLES:
        raise HTTPException(status_code=422, detail="Invalid role")
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == admin.id:
        raise HTTPException(status_code=400, detail="You cannot change your own role")
    user.role = role
    user.ai_limits = {"requests_per_minute": ROLE_AI_LIMITS.get(role, 30)}
    db.commit()
    audit(db, admin.id, "admin.set_role", "user", str(user_id), {"role": role}, request.client.host if request.client else "")
    return user.public()


@router.put("/users/{user_id}/active")
def set_active(
    user_id: int,
    request: Request,
    active: bool = Query(...),
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == admin.id:
        raise HTTPException(status_code=400, detail="You cannot disable your own account")
    user.is_active = active
    db.commit()
    audit(db, admin.id, "admin.set_active", "user", str(user_id), {"active": active}, request.client.host if request.client else "")
    return user.public()


@router.get("/audit-logs")
def audit_logs(
    page: int = 1,
    page_size: int = 25,
    action: str = "",
    user_id: int | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(AuditLog)
    if action:
        query = query.filter(AuditLog.action.ilike(f"%{action}%"))
    if user_id:
        query = query.filter(AuditLog.user_id == user_id)
    total = query.count()
    pages = max(1, math.ceil(total / page_size))
    items = query.order_by(AuditLog.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return {
        "items": [
            {
                "id": log.id,
                "user_id": log.user_id,
                "action": log.action,
                "resource": log.resource,
                "resource_id": log.resource_id,
                "details": log.details,
                "ip": log.ip,
                "created_at": log.created_at.isoformat() if log.created_at else None,
            }
            for log in items
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": pages,
    }

"""FastAPI dependencies: JWT auth, role-based access control, rate limiting."""
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.rate_limit import check_rate_limit
from app.core.security import decode_token
from app.db.session import get_db
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    try:
        payload = decode_token(token)
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = db.get(User, int(payload.get("sub", 0) or 0))
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found or inactive")
    return user


def require_roles(*roles: str):
    """Allow only the listed roles (admins always pass)."""

    def checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles and user.role != "admin":
            raise HTTPException(
                status_code=403,
                detail=f"Role '{user.role}' cannot access this resource.",
            )
        return user

    return checker


def rate_limited(key: str):
    """Enforce per-role AI limits on an endpoint."""

    def dep(user: User = Depends(get_current_user)) -> User:
        check_rate_limit(user.id, user.role, key)
        return user

    return dep

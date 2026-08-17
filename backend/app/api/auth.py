"""Authentication & user account endpoints."""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.logging import audit
from app.core.security import create_access_token, hash_password, verify_password
from app.db.session import get_db
from app.models.library import Institution
from app.models.user import ROLES, ROLE_AI_LIMITS, User
from app.schemas import LoginRequest, PasswordChangeRequest, RegisterRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email.lower()).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is disabled")
    user.last_login = datetime.now(timezone.utc)
    db.commit()
    audit(db, user.id, "auth.login", "user", str(user.id), {"email": user.email}, request.client.host if request.client else "")
    return TokenResponse(access_token=create_access_token(str(user.id), user.role), user=user.public())


@router.post("/register", response_model=TokenResponse)
def register(body: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    email = body.email.lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=409, detail="Email already registered")
    if body.role not in ROLES:
        raise HTTPException(status_code=422, detail=f"Invalid role. Must be one of {ROLES}")
    user = User(
        email=email,
        password_hash=hash_password(body.password),
        full_name=body.full_name,
        role=body.role,
        orcid=body.orcid,
        institution_id=body.institution_id,
        ai_limits={"requests_per_minute": ROLE_AI_LIMITS.get(body.role, 30)},
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    audit(db, user.id, "auth.register", "user", str(user.id), {}, request.client.host if request.client else "")
    return TokenResponse(access_token=create_access_token(str(user.id), user.role), user=user.public())


@router.get("/me")
def me(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    payload = user.public()
    if user.institution_id:
        inst = db.get(Institution, user.institution_id)
        payload["institution"] = inst.name if inst else None
    payload["limits"] = ROLE_AI_LIMITS.get(user.role, 30)
    return payload


@router.post("/change-password")
def change_password(body: PasswordChangeRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not verify_password(body.current_password, user.password_hash):
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    user.password_hash = hash_password(body.new_password)
    db.commit()
    audit(db, user.id, "auth.change_password", "user", str(user.id))
    return {"ok": True, "message": "Password updated"}


@router.get("/roles")
def roles():
    return [{"key": r, "label": {"admin": "Administrator", "researcher": "Researcher", "professor": "Professor", "student": "Student", "reviewer": "Reviewer", "guest": "Guest"}.get(r, r), "limit": ROLE_AI_LIMITS.get(r, 30)} for r in ROLES]

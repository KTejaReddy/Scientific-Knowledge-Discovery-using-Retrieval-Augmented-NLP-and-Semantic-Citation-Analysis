"""Integration center: configure API keys (encrypted at rest), test
connectivity, view health/latency/usage and stream provider logs."""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_roles
from app.core.logging import audit
from app.db.session import get_db
from app.models.analytics import Integration
from app.models.user import User
from app.schemas import IntegrationSave, IntegrationTest
from app.services.integrations import (
    integration_payload,
    provider_list,
    save_integration,
    test_provider,
)

router = APIRouter(prefix="/integrations", tags=["integrations"])


@router.get("")
def list_integrations(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(Integration).filter(Integration.user_id == user.id).all()
    configured = {i.provider: i for i in rows}
    out = []
    for p in provider_list():
        integ = configured.get(p["key"])
        if integ:
            payload = integration_payload(db, integ)
            payload.update({"requires_key": p["requires_key"], "description": p["description"]})
            out.append(payload)
        else:
            out.append(
                {
                    "provider": p["key"],
                    "name": p["name"],
                    "category": p["category"],
                    "description": p["description"],
                    "requires_key": p["requires_key"],
                    "status": "not_configured",
                    "health": "unknown",
                    "latency_ms": 0,
                    "usage_count": 0,
                    "enabled": True,
                    "has_key": False,
                    "logs": [],
                    "default_model": p.get("default_model"),
                }
            )
    return {"items": out}


@router.post("")
def configure_integration(
    body: IntegrationSave,
    request: Request,
    user: User = Depends(require_roles("admin", "researcher", "professor")),
    db: Session = Depends(get_db),
):
    if body.provider not in {p["key"] for p in provider_list()}:
        raise HTTPException(status_code=422, detail="Unknown provider")
    payload = save_integration(db, user.id, body.provider, body.api_key, body.base_url, body.enabled)
    audit(db, user.id, "integrations.save", "integration", body.provider, {"provider": body.provider}, request.client.host if request.client else "")
    return payload


@router.post("/test")
def test_integration(body: IntegrationTest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    result = test_provider(body.provider, body.api_key, body.base_url)
    integ = db.query(Integration).filter(Integration.user_id == user.id, Integration.provider == body.provider).first()
    if integ:
        integ.health = "ok" if result["ok"] else "down"
        integ.latency_ms = result["latency_ms"]
        integ.last_checked = datetime.now(timezone.utc)
        logs = list(integ.logs or [])
        logs.append(
            {
                "ts": datetime.now(timezone.utc).isoformat(),
                "action": "test",
                "ok": result["ok"],
                "message": result["message"],
                "latency_ms": result["latency_ms"],
            }
        )
        integ.logs = logs[-20:]
        db.commit()
    return result


@router.put("/{integration_id}")
def toggle_integration(
    integration_id: int,
    enabled: bool = True,
    user: User = Depends(require_roles("admin", "researcher", "professor")),
    db: Session = Depends(get_db),
):
    integ = db.get(Integration, integration_id)
    if integ is None or integ.user_id != user.id:
        raise HTTPException(status_code=404, detail="Integration not found")
    integ.enabled = enabled
    db.commit()
    return integration_payload(db, integ)

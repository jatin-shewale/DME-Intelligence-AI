from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.tenant import current_context
from app.models.core_models import AuditEvent

router = APIRouter(prefix="/api/v1/audit", tags=["audit"])


@router.get("/events")
def audit_events(db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    return db.query(AuditEvent).filter_by(organization_id=organization_id).order_by(AuditEvent.created_at.desc()).limit(100).all()


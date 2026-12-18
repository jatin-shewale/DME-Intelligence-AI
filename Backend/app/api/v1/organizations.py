from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.tenant import current_context
from app.models.core_models import Organization

router = APIRouter(prefix="/api/v1/organizations", tags=["organizations"])


@router.get("/current")
def current_organization(db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    return db.get(Organization, organization_id)

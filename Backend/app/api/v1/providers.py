from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.tenant import current_context
from app.models.core_models import Provider
from app.schemas.schemas import ProviderCreate

router = APIRouter(prefix="/api/v1/providers", tags=["providers"])


@router.post("", status_code=201)
def create_provider(payload: ProviderCreate, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    if payload.npi and not (len(payload.npi) == 10 and payload.npi.isdigit()):
        raise ValueError("NPI must contain exactly 10 digits")
    provider = Provider(organization_id=organization_id, **payload.model_dump())
    db.add(provider)
    db.commit()
    db.refresh(provider)
    return provider


@router.get("")
def list_providers(db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    return db.query(Provider).filter(Provider.organization_id == organization_id, Provider.deleted_at.is_(None)).all()


@router.get("/{provider_id}")
def get_provider(provider_id: str, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    provider = db.query(Provider).filter_by(id=provider_id, organization_id=organization_id).first()
    if provider is None:
        raise HTTPException(404, "Provider not found")
    return provider


@router.patch("/{provider_id}")
def patch_provider(provider_id: str, payload: dict, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    provider = db.query(Provider).filter_by(id=provider_id, organization_id=organization_id).first()
    if provider is None:
        raise HTTPException(404, "Provider not found")
    allowed = {"name", "npi", "organization_name", "address", "specialty"}
    if payload.get("npi") and not (len(payload["npi"]) == 10 and payload["npi"].isdigit()):
        raise HTTPException(422, "NPI must contain exactly 10 digits")
    for key, value in payload.items():
        if key in allowed:
            setattr(provider, key, value)
    db.commit()
    db.refresh(provider)
    return provider


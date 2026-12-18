from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.tenant import current_context
from app.models.core_models import Patient, Provider
from app.models.operations_models import DMECase
from app.schemas.schemas import CaseCreate, CasePatch

router = APIRouter(prefix="/api/v1/cases", tags=["cases"])


@router.post("", status_code=201)
def create_case(payload: CaseCreate, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    patient = db.query(Patient).filter_by(id=payload.patient_id, organization_id=organization_id).first()
    if patient is None:
        raise HTTPException(404, "Patient not found")
    if payload.provider_id:
        provider = db.query(Provider).filter_by(id=payload.provider_id, organization_id=organization_id).first()
        if provider is None:
            raise HTTPException(404, "Provider not found")
    if db.query(DMECase).filter_by(organization_id=organization_id, case_number=payload.case_number).first():
        raise HTTPException(409, "Case number already exists")
    case = DMECase(organization_id=organization_id, **payload.model_dump())
    db.add(case)
    db.commit()
    db.refresh(case)
    return case


@router.get("")
def list_cases(db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    return db.query(DMECase).filter(DMECase.organization_id == organization_id, DMECase.deleted_at.is_(None)).all()


@router.get("/{case_id}")
def get_case(case_id: str, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    case = db.query(DMECase).filter_by(id=case_id, organization_id=organization_id).first()
    if case is None:
        raise HTTPException(404, "Case not found")
    return case


@router.patch("/{case_id}")
def patch_case(case_id: str, payload: CasePatch, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    case = db.query(DMECase).filter_by(id=case_id, organization_id=organization_id).first()
    if case is None:
        raise HTTPException(404, "Case not found")
    for key, value in payload.model_dump(exclude_none=True).items():
        setattr(case, key, value)
    db.commit()
    db.refresh(case)
    return case


@router.get("/{case_id}/timeline")
def case_timeline(case_id: str, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    case = db.query(DMECase).filter_by(id=case_id, organization_id=organization_id).first()
    if case is None:
        raise HTTPException(404, "Case not found")
    return {"case_id": case_id, "items": [
        {"type": "case_created", "timestamp": case.created_at.isoformat()},
        {"type": "status", "status": case.status, "timestamp": case.updated_at.isoformat()},
    ]}

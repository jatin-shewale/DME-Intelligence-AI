from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.tenant import current_context
from app.models.core_models import Patient
from app.schemas.schemas import PatientCreate

router = APIRouter(prefix="/api/v1/patients", tags=["patients"])


@router.post("", status_code=201)
def create_patient(payload: PatientCreate, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    patient = Patient(organization_id=organization_id, **payload.model_dump())
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


@router.get("")
def list_patients(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), search: str | None = None, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    query = db.query(Patient).filter(Patient.organization_id == organization_id, Patient.deleted_at.is_(None))
    if search:
        pattern = f"%{search}%"
        query = query.filter(or_(Patient.first_name.ilike(pattern), Patient.last_name.ilike(pattern), Patient.member_id.ilike(pattern)))
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.get("/{patient_id}")
def get_patient(patient_id: str, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    patient = db.query(Patient).filter_by(id=patient_id, organization_id=organization_id, deleted_at=None).first()
    if patient is None:
        raise HTTPException(404, "Patient not found")
    return patient


@router.patch("/{patient_id}")
def patch_patient(patient_id: str, payload: dict, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    patient = db.query(Patient).filter_by(id=patient_id, organization_id=organization_id, deleted_at=None).first()
    if patient is None:
        raise HTTPException(404, "Patient not found")
    allowed = {"first_name", "middle_name", "last_name", "date_of_birth", "address", "phone", "member_id"}
    for key, value in payload.items():
        if key in allowed:
            setattr(patient, key, value)
    db.commit()
    db.refresh(patient)
    return patient

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.tenant import current_context
from app.models.operations_models import Equipment

router = APIRouter(prefix="/api/v1/equipment", tags=["equipment"])

SYNTHETIC_CATALOG = [
    {"name": "CPAP device", "category": "sleep_apnea", "hcpcs_code": "E0601"},
    {"name": "Standard wheelchair", "category": "wheelchairs", "hcpcs_code": "K0001"},
    {"name": "Hospital bed", "category": "hospital_beds", "hcpcs_code": "E0250"},
    {"name": "Portable oxygen concentrator", "category": "oxygen", "hcpcs_code": "E0431"},
    {"name": "Walker", "category": "walkers", "hcpcs_code": "E0143"},
]


@router.get("")
def equipment_catalog(db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    items = db.query(Equipment).filter_by(organization_id=organization_id).all()
    return items or [
        {**item, "organization_id": organization_id, "catalog_version": "synthetic-v1-not-source-authority"}
        for item in SYNTHETIC_CATALOG
    ]


@router.get("/hcpcs")
def hcpcs_catalog(search: str = "", db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    del db, organization_id
    term = search.lower()
    return [item for item in SYNTHETIC_CATALOG if term in item["name"].lower() or term in item["hcpcs_code"].lower()]


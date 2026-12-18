import hashlib

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.tenant import current_context
from app.models.policy_models import PolicyDocument
from app.schemas.schemas import PolicyIngest

router = APIRouter(prefix="/api/v1/policies", tags=["policies"])


@router.post("/ingest", status_code=201)
def ingest_policy(payload: PolicyIngest, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    checksum = hashlib.sha256(payload.content.encode("utf-8")).hexdigest()
    if payload.synthetic_marked and "SYNTHETIC_DEVELOPMENT_FIXTURE_NOT_OFFICIAL_POLICY" not in payload.content:
        raise HTTPException(400, "Synthetic fixture content must include the required marker")
    values = payload.model_dump()
    values.pop("synthetic_marked")
    policy = PolicyDocument(
        organization_id=organization_id,
        **values,
        synthetic_marked=payload.synthetic_marked,
        content_checksum=checksum,
        provenance={"source_url": payload.source_url, "retrieved_at": "server-time", "synthetic": payload.synthetic_marked},
    )
    db.add(policy)
    db.commit()
    db.refresh(policy)
    return policy


@router.get("")
def list_policies(db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    return db.query(PolicyDocument).filter_by(organization_id=organization_id).all()


@router.get("/{policy_id}")
def get_policy(policy_id: str, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    policy = db.query(PolicyDocument).filter_by(id=policy_id, organization_id=organization_id).first()
    if policy is None:
        raise HTTPException(404, "Policy not found")
    return policy


@router.post("/{policy_id}/verify")
def verify_policy(policy_id: str, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    policy = db.query(PolicyDocument).filter_by(id=policy_id, organization_id=organization_id).first()
    if policy is None:
        raise HTTPException(404, "Policy not found")
    if policy.synthetic_marked:
        raise HTTPException(400, "Synthetic policies cannot be verified for production use")
    policy.status = "pending_review"
    db.commit()
    return policy


@router.post("/{policy_id}/publish")
def publish_policy(policy_id: str, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    policy = db.query(PolicyDocument).filter_by(id=policy_id, organization_id=organization_id).first()
    if policy is None:
        raise HTTPException(404, "Policy not found")
    if policy.synthetic_marked:
        raise HTTPException(400, "Synthetic policies cannot be published")
    if policy.status != "pending_review":
        raise HTTPException(409, "Policy must pass verification first")
    policy.status = "published"
    db.commit()
    return policy

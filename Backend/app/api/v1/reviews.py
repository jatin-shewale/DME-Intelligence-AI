from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.tenant import current_context
from app.models.core_models import AuditEvent
from app.models.operations_models import Approval, DMECase, HumanReview, WorkflowExecution
from app.schemas.schemas import CommentCreate, ReviewDecision

router = APIRouter(prefix="/api/v1", tags=["reviews"])


@router.get("/reviews/queue")
def review_queue(db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    return db.query(HumanReview).filter_by(organization_id=organization_id, status="pending").all()


@router.get("/reviews/{review_id}")
def get_review(review_id: str, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    review = db.query(HumanReview).filter_by(id=review_id, organization_id=organization_id).first()
    if review is None:
        raise HTTPException(404, "Review not found")
    return review


@router.post("/reviews/{review_id}/decision")
def review_decision(review_id: str, payload: ReviewDecision, db: Session = Depends(get_db), context=Depends(current_context)):
    user, organization_id = context
    review = db.query(HumanReview).filter_by(id=review_id, organization_id=organization_id).first()
    if review is None:
        raise HTTPException(404, "Review not found")
    if user.role not in {"administrator", "reviewer"}:
        raise HTTPException(403, "Reviewer or administrator role required")
    if payload.decision not in {"approved", "rejected"}:
        raise HTTPException(422, "Decision must be approved or rejected")
    if not payload.reason or not payload.reason.strip():
        raise HTTPException(422, "A reason is required for an approval or rejection")
    if review.status != "pending":
        raise HTTPException(409, "This review already has a decision")
    review.status = payload.decision
    approval = Approval(
        organization_id=organization_id,
        case_id=review.case_id,
        reviewer_id=user.id,
        decision=payload.decision,
        reason=payload.reason,
    )
    case = db.get(DMECase, review.case_id)
    if case:
        case.status = payload.decision
    execution = None
    if review.execution_id:
        execution = db.query(WorkflowExecution).filter_by(
            id=review.execution_id,
            organization_id=organization_id,
        ).first()
    if execution:
        state = dict(execution.state_json or {})
        state["human_decision"] = {
            "decision": payload.decision,
            "reviewer_id": user.id,
            "reason": payload.reason,
        }
        execution.state_json = state
        execution.status = payload.decision
        execution.current_node = "human_decision"
    db.add(approval)
    db.add(AuditEvent(
        organization_id=organization_id,
        actor_id=user.id,
        action=f"review.{payload.decision}",
        resource_type="DMECase",
        resource_id=review.case_id,
        details={"review_id": review.id, "reason": payload.reason},
    ))
    db.commit()
    db.refresh(review)
    return review


@router.post("/reviews/{review_id}/comments")
def review_comment(review_id: str, payload: CommentCreate, db: Session = Depends(get_db), context=Depends(current_context)):
    user, organization_id = context
    review = db.query(HumanReview).filter_by(id=review_id, organization_id=organization_id).first()
    if review is None:
        raise HTTPException(404, "Review not found")
    comments = list(review.comments or [])
    comments.append({"reviewer_id": user.id, "comment": payload.comment})
    review.comments = comments
    db.commit()
    return review

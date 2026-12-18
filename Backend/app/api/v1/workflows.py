from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.tenant import current_context
from app.models.operations_models import DMECase, Document, WorkflowExecution
from app.workflows.graphs.realtime_case_workflow import run_case_workflow

router = APIRouter(prefix="/api/v1/workflows", tags=["workflows"])


@router.post("/cases/{case_id}/start", status_code=202)
def start_workflow(
    case_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    context=Depends(current_context),
):
    _, organization_id = context
    case = db.query(DMECase).filter_by(
        id=case_id,
        organization_id=organization_id,
        deleted_at=None,
    ).first()
    if case is None:
        raise HTTPException(404, "Case not found")
    documents = db.query(Document).filter_by(
        case_id=case_id,
        organization_id=organization_id,
        deleted_at=None,
    ).all()
    real_document_count = sum(
        1 for document in documents
        if not (document.classification or {}).get("synthetic", False)
    )
    if not real_document_count:
        raise HTTPException(
            409,
            "Upload at least one real source document. Synthetic development fixtures are excluded from analysis.",
        )
    active = db.query(WorkflowExecution).filter(
        WorkflowExecution.case_id == case_id,
        WorkflowExecution.organization_id == organization_id,
        WorkflowExecution.status.in_(["queued", "processing"]),
    ).first()
    if active:
        return active
    execution = WorkflowExecution(
        organization_id=organization_id,
        case_id=case_id,
        status="queued",
        current_node="queued",
        state_json={"case_id": case_id, "stage": "queued"},
    )
    db.add(execution)
    case.status = "processing"
    db.commit()
    db.refresh(execution)
    background_tasks.add_task(
        run_case_workflow,
        execution.id,
        case_id,
        organization_id,
    )
    return execution


@router.get("")
def list_executions(db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    return (
        db.query(WorkflowExecution)
        .filter_by(organization_id=organization_id)
        .order_by(WorkflowExecution.created_at.desc())
        .limit(100)
        .all()
    )


@router.get("/{execution_id}")
def get_execution(execution_id: str, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    execution = db.query(WorkflowExecution).filter_by(
        id=execution_id,
        organization_id=organization_id,
    ).first()
    if execution is None:
        raise HTTPException(404, "Workflow execution not found")
    return execution


@router.post("/{execution_id}/resume")
def resume_execution(execution_id: str, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    execution = db.query(WorkflowExecution).filter_by(
        id=execution_id,
        organization_id=organization_id,
    ).first()
    if execution is None:
        raise HTTPException(404, "Workflow execution not found")
    if execution.status not in {"needs_review", "needs_information", "insufficient_policy_evidence"}:
        raise HTTPException(409, "Only a workflow waiting for human review can be resumed")
    state = dict(execution.state_json or {})
    state["stage"] = "human_review_complete"
    execution.state_json = state
    execution.status = "ready_for_human_approval"
    execution.current_node = "human_review_complete"
    db.commit()
    db.refresh(execution)
    return execution


@router.post("/{execution_id}/cancel")
def cancel_execution(execution_id: str, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    execution = db.query(WorkflowExecution).filter_by(
        id=execution_id,
        organization_id=organization_id,
    ).first()
    if execution is None:
        raise HTTPException(404, "Workflow execution not found")
    if execution.status not in {"queued", "processing"}:
        raise HTTPException(409, "Only queued or processing executions can be cancelled")
    execution.status = "cancelled"
    execution.current_node = "cancelled"
    db.commit()
    return execution

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.tenant import current_context
from app.models.operations_models import DMECase, Document, WorkflowExecution
from app.workflows.graphs.realtime_case_workflow import run_case_workflow

router = APIRouter(prefix="/api/v1/cases", tags=["assessment"])


@router.get("/{case_id}/assessment")
def get_assessment(case_id: str, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    case = db.query(DMECase).filter_by(id=case_id, organization_id=organization_id).first()
    if case is None:
        raise HTTPException(404, "Case not found")
    execution = (
        db.query(WorkflowExecution)
        .filter_by(case_id=case_id, organization_id=organization_id)
        .order_by(WorkflowExecution.created_at.desc())
        .first()
    )
    saved_assessment = (execution.state_json or {}).get("assessment") if execution else None
    if saved_assessment:
        assessment_status = (
            execution.status
            if execution.status in {"approved", "rejected"}
            else saved_assessment.get("assessment_status")
        )
        return {
            "case_id": case_id,
            **saved_assessment,
            "assessment_status": assessment_status,
            "workflow_execution_id": execution.id,
            "workflow_status": execution.status,
            "policy_status": (execution.state_json or {}).get("policy_status", "unknown"),
            "limitations": [
                "AI-generated recommendation only",
                "Documentation completeness does not establish coverage eligibility",
            ],
        }
    return {
        "case_id": case_id,
        "assessment_status": execution.status if execution else "not_started",
        "workflow_status": execution.status if execution else "not_started",
        "policy_status": "not_evaluated",
        "criteria": [],
        "missing_information": [],
        "conflicts": [],
        "limitations": [
            "AI-generated recommendation only",
            "Documentation completeness does not establish coverage eligibility",
        ],
    }


@router.post("/{case_id}/assessment/run")
def run_assessment(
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
    if not any(not (document.classification or {}).get("synthetic", False) for document in documents):
        raise HTTPException(
            409,
            "Upload at least one real source document. Synthetic development fixtures are excluded from analysis.",
        )
    execution = WorkflowExecution(
        organization_id=organization_id,
        case_id=case.id,
        status="queued",
        current_node="queued",
        state_json={"case_id": case.id, "stage": "queued"},
    )
    db.add(execution)
    case.status = "processing"
    db.commit()
    db.refresh(execution)
    background_tasks.add_task(run_case_workflow, execution.id, case.id, organization_id)
    return {"execution_id": execution.id, "status": execution.status}


@router.get("/{case_id}/report")
def get_report(case_id: str, db: Session = Depends(get_db), context=Depends(current_context)):
    assessment = get_assessment(case_id, db, context)
    _, organization_id = context
    case = db.query(DMECase).filter_by(id=case_id, organization_id=organization_id).first()
    return {
        "report_type": "DME_CASE_ASSESSMENT",
        "case": {"id": case.id, "case_number": case.case_number, "status": case.status},
        "assessment": assessment,
        "workflow": {
            "execution_id": assessment.get("workflow_execution_id"),
            "status": assessment.get("workflow_status"),
        },
        "ai_generated_content": True,
        "human_approved": case.status == "approved",
        "disclaimer": "This report contains AI-generated recommendations and is not a coverage determination.",
    }

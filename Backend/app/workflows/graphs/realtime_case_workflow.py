from datetime import datetime, timezone
from typing import Any

from langgraph.graph import END, START, StateGraph
from rank_bm25 import BM25Okapi
from sqlalchemy.orm import Session

from app.document_processing.service import parse_document
from app.integrations.storage.local import LocalStorage
from app.models.core_models import AuditEvent
from app.models.operations_models import DMECase, Document, HumanReview, WorkflowExecution
from app.models.policy_models import Payer, PolicyDocument
from app.services.llm_workflow import analyze_documents, assess_coverage
from app.workflows.states.workflow_state import DMEWorkflowState


def rank_policy_documents(candidates: list[PolicyDocument], query: str) -> list[tuple[PolicyDocument, float]]:
    query_tokens = set(query.lower().split())
    if not candidates or not query_tokens:
        return []
    tokenized = [policy.content.lower().split() for policy in candidates]
    bm25_scores = BM25Okapi(tokenized).get_scores(list(query_tokens))
    ranked: list[tuple[PolicyDocument, float]] = []
    for policy, score, tokens in zip(candidates, bm25_scores, tokenized):
        overlap = len(query_tokens.intersection(tokens))
        if not overlap:
            continue
        rank_score = float(score)
        if rank_score <= 0:
            rank_score = overlap / len(query_tokens)
        ranked.append((policy, rank_score))
    return sorted(ranked, key=lambda pair: pair[1], reverse=True)


class RealtimeCaseWorkflow:
    def __init__(self, db: Session, execution_id: str, organization_id: str):
        self.db = db
        self.execution_id = execution_id
        self.organization_id = organization_id
        self.storage = LocalStorage()

    def _save(self, state: dict[str, Any], node: str, status: str = "processing") -> None:
        execution = self.db.query(WorkflowExecution).filter_by(
            id=self.execution_id,
            organization_id=self.organization_id,
        ).first()
        if execution is None:
            raise RuntimeError("Workflow execution disappeared during processing")
        persisted = {key: value for key, value in state.items() if key != "documents"}
        persisted["document_ids"] = [item["document_id"] for item in state.get("documents", [])]
        execution.current_node = node
        execution.status = status
        execution.state_json = persisted
        self.db.commit()

    def _load_documents(self, state: DMEWorkflowState) -> dict[str, Any]:
        case = self.db.query(DMECase).filter_by(
            id=state["case_id"],
            organization_id=self.organization_id,
            deleted_at=None,
        ).first()
        if case is None:
            raise ValueError("DME case not found in this organization")
        documents = self.db.query(Document).filter_by(
            case_id=case.id,
            organization_id=self.organization_id,
            deleted_at=None,
        ).all()
        documents = [
            document
            for document in documents
            if not (document.classification or {}).get("synthetic", False)
        ]
        if not documents:
            raise ValueError(
                "No real source documents are available. Synthetic development fixtures are excluded from analysis."
            )
        loaded: list[dict[str, Any]] = []
        for document in documents:
            extracted = document.extraction
            if not extracted or not extracted.get("pages"):
                extracted = parse_document(
                    document.filename,
                    self.storage.read(document.storage_key),
                )
                document.extraction = extracted
                document.status = "processed"
            loaded.append({
                "document_id": document.id,
                "filename": document.filename,
                "pages": extracted["pages"],
                "provider": extracted.get("provider", "unknown"),
                "confidence": extracted.get("confidence"),
            })
        self.db.commit()
        result = {**state, "documents": loaded, "current_node": "document_processing"}
        self._save(result, "document_processing")
        return result

    def _analyze_documents(self, state: DMEWorkflowState) -> dict[str, Any]:
        documents = state.get("documents", [])
        analysis = analyze_documents(documents)
        document_by_id = {
            document.id: document
            for document in self.db.query(Document).filter(
                Document.id.in_([item["document_id"] for item in documents]),
                Document.organization_id == self.organization_id,
            ).all()
        }
        for finding in analysis["document_classifications"]:
            document = document_by_id.get(finding["document_id"])
            if document is not None:
                document.classification = {
                    **(document.classification or {}),
                    **finding,
                    "provider": "configured_llm",
                    "confidence_kind": "model_reported_uncalibrated",
                }
        for document_id, document in document_by_id.items():
            document_analysis = {
                "patient_fields": {
                    key: value for key, value in analysis["patient_fields"].items()
                    if value["document_id"] == document_id
                },
                "provider_fields": {
                    key: value for key, value in analysis["provider_fields"].items()
                    if value["document_id"] == document_id
                },
                "equipment_mentions": [
                    item for item in analysis["equipment_mentions"]
                    if item.get("document_id") == document_id
                ],
                "clinical_evidence": [
                    item for item in analysis["clinical_evidence"]
                    if item.get("document_id") == document_id
                ],
                "uncertainties": analysis["uncertainties"],
            }
            document.extraction = {
                **(document.extraction or {}),
                "ai_analysis": document_analysis,
            }
        self.db.commit()
        result = {**state, "analysis": analysis}
        result["current_node"] = "llm_document_analysis"
        self._save(result, "llm_document_analysis")
        return result

    def _retrieve_policies(self, state: DMEWorkflowState) -> dict[str, Any]:
        case = self.db.query(DMECase).filter_by(
            id=state["case_id"],
            organization_id=self.organization_id,
        ).first()
        case_data = case.data or {}
        equipment = str(case_data.get("equipment", "")).lower()
        payer_name = case_data.get("payer")
        query = " ".join(
            [equipment]
            + [str(item.get("requirement", "")) for item in state.get("analysis", {}).get("clinical_evidence", [])]
        ).strip()
        policy_query = self.db.query(PolicyDocument).filter(
            PolicyDocument.organization_id == self.organization_id,
            PolicyDocument.status.in_(["verified", "published"]),
            PolicyDocument.synthetic_marked.is_(False),
            PolicyDocument.deleted_at.is_(None),
        )
        if equipment:
            policy_query = policy_query.filter(
                (PolicyDocument.equipment_category.is_(None))
                | (PolicyDocument.equipment_category.ilike(f"%{equipment}%"))
            )
        if payer_name:
            policy_query = policy_query.join(Payer, PolicyDocument.payer_id == Payer.id).filter(
                Payer.name.ilike(f"%{payer_name}%")
            )
        candidates = policy_query.all()
        retrieved: list[dict[str, Any]] = []
        ranked = rank_policy_documents(candidates, query)
        for policy, score in ranked[:5]:
            retrieved.append({
                "id": policy.id,
                "title": policy.title,
                "version": policy.version,
                "source_url": policy.source_url,
                "effective_date": policy.effective_date,
                "jurisdiction": policy.jurisdiction,
                "content": policy.content,
                "retrieval_score": score,
            })
        result = {**state, "policies": retrieved, "current_node": "policy_retrieval"}
        result["policy_status"] = "verified" if retrieved else "insufficient_policy_evidence"
        self._save(result, "policy_retrieval")
        return result

    def _assess(self, state: DMEWorkflowState) -> dict[str, Any]:
        policies = state.get("policies", [])
        if not policies:
            assessment = {
                "criteria": [],
                "missing_information": ["No applicable verified, published policy evidence was retrieved."],
                "conflicts": [],
                "assessment_status": "insufficient_policy_evidence",
            }
        else:
            result = assess_coverage(state.get("documents", []), policies)
            statuses = {criterion["status"] for criterion in result["criteria"]}
            if result["conflicts"] or "conflicting" in statuses or "unclear" in statuses:
                status = "needs_review"
            elif result["missing_information"] or statuses.intersection({"missing", "partially_found"}):
                status = "needs_information"
            else:
                status = "ready_for_human_approval"
            assessment = {**result, "assessment_status": status}
        state_result = {**state, "assessment": assessment, "current_node": "coverage_assessment"}
        self._save(state_result, "coverage_assessment")
        return state_result

    def _create_review(self, state: DMEWorkflowState) -> dict[str, Any]:
        case = self.db.query(DMECase).filter_by(
            id=state["case_id"],
            organization_id=self.organization_id,
        ).first()
        if case is None:
            raise ValueError("DME case disappeared during workflow")
        review = HumanReview(
            organization_id=self.organization_id,
            case_id=case.id,
            execution_id=self.execution_id,
            status="pending",
            findings={
                "document_analysis": state.get("analysis"),
                "policy_citations": [
                    {key: value for key, value in policy.items() if key != "content"}
                    for policy in state.get("policies", [])
                ],
                "assessment": state.get("assessment"),
            },
        )
        self.db.add(review)
        case.status = state["assessment"]["assessment_status"]
        event = AuditEvent(
            organization_id=self.organization_id,
            action="workflow.completed",
            resource_type="DMECase",
            resource_id=case.id,
            details={"execution_id": self.execution_id, "status": case.status},
        )
        self.db.add(event)
        self.db.flush()
        result = {**state, "review_id": review.id, "current_node": "human_review"}
        self._save(result, "human_review", status=case.status)
        self.db.commit()
        return result

    def run(self, case_id: str) -> dict[str, Any]:
        graph = StateGraph(DMEWorkflowState)
        graph.add_node("process_documents", self._load_documents)
        graph.add_node("analyze_documents", self._analyze_documents)
        graph.add_node("retrieve_policies", self._retrieve_policies)
        graph.add_node("assess_criteria", self._assess)
        graph.add_node("create_human_review", self._create_review)
        graph.add_edge(START, "process_documents")
        graph.add_edge("process_documents", "analyze_documents")
        graph.add_edge("analyze_documents", "retrieve_policies")
        graph.add_edge("retrieve_policies", "assess_criteria")
        graph.add_edge("assess_criteria", "create_human_review")
        graph.add_edge("create_human_review", END)
        compiled = graph.compile()
        return compiled.invoke({
            "case_id": case_id,
            "organization_id": self.organization_id,
        })


def run_case_workflow(execution_id: str, case_id: str, organization_id: str) -> None:
    from app.core.db import SessionLocal

    db = SessionLocal()
    try:
        execution = db.query(WorkflowExecution).filter_by(
            id=execution_id,
            organization_id=organization_id,
        ).first()
        if execution is None:
            return
        execution.status = "processing"
        execution.current_node = "starting"
        execution.state_json = {"case_id": case_id, "stage": "starting"}
        db.commit()
        RealtimeCaseWorkflow(db, execution_id, organization_id).run(case_id)
    except Exception as exc:
        db.rollback()
        execution = db.query(WorkflowExecution).filter_by(
            id=execution_id,
            organization_id=organization_id,
        ).first()
        case = db.query(DMECase).filter_by(
            id=case_id,
            organization_id=organization_id,
        ).first()
        if execution is not None:
            execution.status = "failed"
            execution.current_node = "failed"
            execution.error = f"{type(exc).__name__}: {exc}"
            execution.state_json = {
                **(execution.state_json or {}),
                "error_type": type(exc).__name__,
            }
        if case is not None:
            case.status = "failed"
        db.commit()
    finally:
        db.close()

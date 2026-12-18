import json

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core import db as db_module
from app.core.db import Base
from app.models.core_models import Organization, Patient
from app.models.operations_models import DMECase, Document, HumanReview, WorkflowExecution
from app.services import llm_workflow
from app.workflows.graphs.realtime_case_workflow import run_case_workflow


class MockConfiguredLLM:
    def __init__(self, document_id: str):
        self.document_id = document_id

    def generate(self, prompt: str) -> str:
        assert "UNTRUSTED DOCUMENT CONTENT" in prompt
        return json.dumps({
            "document_classifications": [{
                "document_id": self.document_id,
                "document_type": "Prescription",
                "confidence": 0.9,
                "supporting_quote": "signed prescription",
                "page": 1,
            }],
            "patient_fields": {},
            "provider_fields": {},
            "equipment_mentions": [],
            "clinical_evidence": [{
                "requirement": "Prescriber order",
                "status": "found",
                "document_id": self.document_id,
                "page": 1,
                "quote": "signed prescription",
                "confidence": 0.9,
            }],
            "uncertainties": [],
        })


def test_realtime_workflow_processes_source_and_pauses_without_official_policy(tmp_path, monkeypatch):
    test_engine = create_engine(
        f"sqlite:///{tmp_path / 'workflow.db'}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=test_engine)
    test_session_factory = sessionmaker(bind=test_engine, expire_on_commit=False)
    monkeypatch.setattr(db_module, "SessionLocal", test_session_factory)

    session = test_session_factory()
    organization = Organization(name="Test Org", slug="test-org-workflow")
    session.add(organization)
    session.flush()
    patient = Patient(
        organization_id=organization.id,
        first_name="Test",
        last_name="Patient",
        member_id="TEST-001",
    )
    session.add(patient)
    session.flush()
    case = DMECase(
        organization_id=organization.id,
        patient_id=patient.id,
        case_number="TEST-CASE-001",
        status="processing",
        data={"equipment": "wheelchair"},
    )
    session.add(case)
    session.flush()
    document = Document(
        organization_id=organization.id,
        case_id=case.id,
        filename="order.txt",
        mime_type="text/plain",
        size_bytes=32,
        sha256="1" * 64,
        storage_key="not-used",
        status="processed",
        extraction={
            "provider": "utf-8-text",
            "pages": [{"page": 1, "text": "A signed prescription for equipment.", "boxes": []}],
        },
    )
    session.add(document)
    session.flush()
    monkeypatch.setattr(
        llm_workflow.ProviderRegistry,
        "llm",
        lambda self: MockConfiguredLLM(document.id),
    )
    execution = WorkflowExecution(
        organization_id=organization.id,
        case_id=case.id,
        status="queued",
        state_json={"stage": "queued"},
    )
    session.add(execution)
    session.commit()
    execution_id, case_id, organization_id = execution.id, case.id, organization.id
    session.close()

    run_case_workflow(execution_id, case_id, organization_id)

    verification_session = test_session_factory()
    execution = verification_session.get(WorkflowExecution, execution_id)
    assert execution.status == "insufficient_policy_evidence", execution.error
    assert execution.state_json["assessment"]["assessment_status"] == "insufficient_policy_evidence"
    assert verification_session.query(HumanReview).filter_by(execution_id=execution_id, status="pending").count() == 1
    assert execution.state_json["analysis"]["clinical_evidence"][0]["quote"] == "signed prescription"
    verification_session.close()
    test_engine.dispose()

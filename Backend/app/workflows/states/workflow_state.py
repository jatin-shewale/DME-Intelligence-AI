from typing import TypedDict, Any


class DMEWorkflowState(TypedDict, total=False):
    case_id: str
    organization_id: str
    document_text: str
    document_id: str
    classification: dict[str, Any]
    patient: dict[str, Any]
    provider: dict[str, Any]
    equipment: dict[str, Any]
    evidence: dict[str, Any]
    policy_citations: dict[str, Any]
    assessment_status: str
    missing_information: list[str]
    requires_human_review: bool
    human_approved: bool
    final_report: dict[str, Any]
    error: str
    documents: list[dict[str, Any]]
    analysis: dict[str, Any]
    policies: list[dict[str, Any]]
    policy_status: str
    assessment: dict[str, Any]
    review_id: str
    current_node: str

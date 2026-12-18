from typing import Any

from app.agents.base import AgentResult, BaseAgent


class ClinicalEvidenceAgent(BaseAgent):
    name = "clinical_evidence"

    def execute(self, input_data: dict[str, Any]) -> AgentResult:
        text = input_data.get("text", "").lower()
        requirements = [
            ("Prescriber order", ["prescription", "physician order", "signed order"]),
            ("Medical necessity statement", ["medical necessity", "clinically necessary"]),
            ("Clinical diagnosis", ["diagnosis", "icd"]),
            ("Face-to-face documentation", ["face-to-face", "f2f encounter"]),
        ]
        matrix = []
        for requirement, terms in requirements:
            evidence = [term for term in terms if term in text]
            status = "found" if evidence else "missing"
            matrix.append({
                "requirement": requirement,
                "status": status,
                "evidence": [{"document_id": input_data.get("document_id"), "quote": evidence[0]}] if evidence else [],
                "missing_reason": None if evidence else "No source evidence found",
                "requires_human_review": not evidence,
            })
        return AgentResult(
            status="completed",
            provenance={"provider": "deterministic_evidence_matching", "not_a_clinical_determination": True},
            output={"evidence_matrix": matrix},
        )


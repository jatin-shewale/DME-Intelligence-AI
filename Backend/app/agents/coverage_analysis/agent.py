from typing import Any

from app.agents.base import AgentResult, BaseAgent


class CoverageCriteriaAnalysisAgent(BaseAgent):
    name = "coverage_analysis"

    def execute(self, input_data: dict[str, Any]) -> AgentResult:
        evidence = input_data.get("evidence_matrix", [])
        citations = input_data.get("policy_citations", [])
        missing = [item["requirement"] for item in evidence if item["status"] == "missing"]
        if not citations:
            status = "insufficient_policy_evidence"
        elif missing:
            status = "needs_information"
        else:
            status = "needs_review"
        return AgentResult(
            status="completed",
            provenance={"rules": "deterministic", "policy_citations": citations},
            output={
                "assessment_status": status,
                "missing_information": missing,
                "limitations": [
                    "Documentation completeness does not establish coverage eligibility",
                    "AI-generated recommendation only",
                ],
            },
        )


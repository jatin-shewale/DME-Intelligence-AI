from typing import Any

from app.agents.base import AgentResult, BaseAgent


class PayerPolicyRetrievalAgent(BaseAgent):
    name = "policy_retrieval"

    def execute(self, input_data: dict[str, Any]) -> AgentResult:
        policies = input_data.get("verified_policies", [])
        if not policies:
            return AgentResult(
                status="insufficient_policy_evidence",
                provenance={"source": "database"},
                output={"policy_citations": []},
                errors=["No verified or published policy evidence was available"],
            )
        citations = [
            {
                "policy_id": policy.id,
                "policy_title": policy.title,
                "policy_version": policy.version,
                "source_url": policy.source_url,
                "effective_date": policy.effective_date,
                "source_document_id": policy.id,
            }
            for policy in policies
        ]
        return AgentResult(status="completed", provenance={"source": "database"}, output={"policy_citations": citations})


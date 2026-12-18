from typing import Any

from app.agents.base import AgentResult, BaseAgent


class FinalReportAgent(BaseAgent):
    name = "final_report"

    def execute(self, input_data: dict[str, Any]) -> AgentResult:
        return AgentResult(
            status="completed",
            provenance={"generator": "structured_report"},
            output={
                "report_type": "DME_CASE_ASSESSMENT",
                "case_id": input_data["case_id"],
                "assessment": input_data,
                "ai_generated": True,
                "human_approved": input_data.get("human_approved", False),
                "disclaimer": "This report contains AI-generated recommendations and is not a coverage determination.",
            },
        )

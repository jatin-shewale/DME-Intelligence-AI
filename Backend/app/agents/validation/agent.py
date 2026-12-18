from typing import Any

from app.agents.base import AgentResult, BaseAgent


class ValidationAgent(BaseAgent):
    name = "validation"

    def execute(self, input_data: dict[str, Any]) -> AgentResult:
        confidence_values = input_data.get("confidence_values", [])
        low_confidence = any(value < 0.70 for value in confidence_values)
        missing = input_data.get("missing_information", [])
        return AgentResult(
            status="completed",
            provenance={"provider": "deterministic_validator"},
            output={
                "valid": not low_confidence and not missing,
                "requires_human_review": low_confidence or bool(missing),
                "errors": ["Missing required information"] if missing else [],
            },
        )


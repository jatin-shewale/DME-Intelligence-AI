import re
from typing import Any

from app.agents.base import AgentResult, BaseAgent


class PatientExtractionAgent(BaseAgent):
    name = "patient_extraction"

    def execute(self, input_data: dict[str, Any]) -> AgentResult:
        text = input_data.get("text", "")
        dob_match = re.search(r"\b(?:dob|date of birth)\s*[:\-]?\s*(\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4})", text, re.I)
        member_match = re.search(r"\b(?:member|subscriber)(?: id)?\s*[:\-]?\s*([A-Z0-9\-]{4,30})", text, re.I)
        fields: dict[str, Any] = {}
        if dob_match:
            fields["date_of_birth"] = {"original": dob_match.group(1), "confidence": 0.90, "validation_status": "unverified"}
        if member_match:
            fields["member_id"] = {"original": member_match.group(1), "confidence": 0.88, "validation_status": "unverified"}
        return AgentResult(
            status="completed",
            provenance={"provider": "local_regex", "source_document_id": input_data.get("document_id")},
            output={"fields": fields, "review_required": len(fields) == 0},
        )


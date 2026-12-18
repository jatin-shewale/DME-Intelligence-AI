import re
from typing import Any

from app.agents.base import AgentResult, BaseAgent


class DocumentClassificationAgent(BaseAgent):
    name = "document_classifier"

    def execute(self, input_data: dict[str, Any]) -> AgentResult:
        text = input_data.get("text", "")
        lowered = text.lower()
        rules = [
            ("Prescription", r"\b(prescription|prescribe|dispensing|rx)\b"),
            ("Letter of Medical Necessity", r"\b(letter of medical necessity|medical necessity)\b"),
            ("Face-to-Face Encounter", r"\b(face[- ]to[- ]face|f2f encounter)\b"),
            ("Sleep Study", r"\b(polysomnography|sleep study|ahi)\b"),
            ("Insurance Card", r"\b(member id|subscriber|plan id)\b"),
            ("Proof of Delivery", r"\b(proof of delivery|signed delivery|delivered)\b"),
        ]
        matches = [(name, pattern) for name, pattern in rules if re.search(pattern, lowered)]
        if matches:
            document_type = matches[0][0]
        else:
            document_type = "Other"
        return AgentResult(
            status="completed",
            provenance={"provider": "deterministic_rules", "pages": input_data.get("pages", [])},
            output={
                "document_type": document_type,
                "confidence": None,
                "review_required": not matches,
                "supporting_text": text[:500],
            },
        )


import re
from typing import Any

from app.agents.base import AgentResult, BaseAgent


def valid_npi(npi: str) -> bool:
    if not re.fullmatch(r"\d{10}", npi):
        return False
    digits = [int(digit) for digit in ("80840" + npi[:9])]
    total = sum(digits[index] * (2 if (index % 2 == 0) else 1) for index in range(len(digits)))
    if total % 10:
        total = 10 - (total % 10)
    else:
        total = 0
    return total == int(npi[-1])


class ProviderExtractionAgent(BaseAgent):
    name = "provider_extraction"

    def execute(self, input_data: dict[str, Any]) -> AgentResult:
        text = input_data.get("text", "")
        npi_match = re.search(r"\bNPI\s*[:\-]?\s*(\d{10})\b", text, re.I)
        npi = npi_match.group(1) if npi_match else None
        fields: dict[str, Any] = {}
        if npi:
            fields["npi"] = {
                "original": npi,
                "confidence": 1.0,
                "validation_status": "valid" if valid_npi(npi) else "invalid_format",
            }
        return AgentResult(
            status="completed",
            provenance={"provider": "local_regex", "source_document_id": input_data.get("document_id")},
            output={"fields": fields, "review_required": npi is None or fields["npi"]["validation_status"] != "valid"},
        )


from typing import Any

from app.agents.base import AgentResult, BaseAgent


CATALOG = [
    {"name": "CPAP", "category": "sleep_apnea", "hcpcs_code": "E0601", "aliases": ["cpap", "continuous positive airway pressure"]},
    {"name": "Standard wheelchair", "category": "wheelchairs", "hcpcs_code": "K0001", "aliases": ["wheelchair"]},
    {"name": "Hospital bed", "category": "hospital_beds", "hcpcs_code": "E0250", "aliases": ["hospital bed"]},
    {"name": "Portable oxygen concentrator", "category": "oxygen", "hcpcs_code": "E0431", "aliases": ["oxygen concentrator", "portable oxygen"]},
    {"name": "Walker", "category": "walkers", "hcpcs_code": "E0143", "aliases": ["walker"]},
]


class EquipmentIdentificationAgent(BaseAgent):
    name = "equipment_identification"

    def execute(self, input_data: dict[str, Any]) -> AgentResult:
        text = input_data.get("text", "").lower()
        candidates = []
        for item in CATALOG:
            if any(alias in text for alias in item["aliases"]):
                candidates.append({
                    "name": item["name"],
                    "category": item["category"],
                    "hcpcs_code": item["hcpcs_code"],
                    "catalog_version": "synthetic-v1-not-source-authority",
                    "confidence": 0.80,
                    "review_required": False,
                })
        return AgentResult(
            status="completed",
            provenance={"provider": "maintained-synthetic-catalog", "synthetic": True},
            output={"candidates": candidates, "review_required": not candidates},
        )


import pytest

from app.services import llm_workflow


class FakeProvider:
    def __init__(self, response: str):
        self.response = response

    def generate(self, prompt: str) -> str:
        assert "UNTRUSTED DOCUMENT CONTENT" in prompt
        return self.response


def test_analysis_requires_source_page_quotes(monkeypatch):
    monkeypatch.setattr(
        llm_workflow.ProviderRegistry,
        "llm",
        lambda self: FakeProvider(
            """{"document_classifications":[{"document_id":"doc-1","document_type":"Prescription","confidence":0.9,"supporting_quote":"signed order","page":1}],
            "patient_fields":{},"provider_fields":{},"equipment_mentions":[],"clinical_evidence":[],"uncertainties":[]}"""
        ),
    )
    with pytest.raises(ValueError, match="not present"):
        llm_workflow.analyze_documents([{
            "document_id": "doc-1",
            "filename": "order.txt",
            "pages": [{"page": 1, "text": "No order text here.", "boxes": []}],
        }])


def test_analysis_accepts_exact_source_quotes(monkeypatch):
    monkeypatch.setattr(
        llm_workflow.ProviderRegistry,
        "llm",
        lambda self: FakeProvider(
            """{"document_classifications":[{"document_id":"doc-1","document_type":"Prescription","confidence":0.9,"supporting_quote":"signed order","page":1}],
            "patient_fields":{},"provider_fields":{},"equipment_mentions":[],"clinical_evidence":[],"uncertainties":[]}"""
        ),
    )
    result = llm_workflow.analyze_documents([{
        "document_id": "doc-1",
        "filename": "order.txt",
        "pages": [{"page": 1, "text": "This is a signed order for equipment.", "boxes": []}],
    }])
    assert result["document_classifications"][0]["document_type"] == "Prescription"

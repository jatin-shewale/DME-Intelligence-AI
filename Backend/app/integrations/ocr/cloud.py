from typing import Any

from app.core.config import get_settings


class CloudProviderDisabledError(RuntimeError):
    pass


class AzureDocumentIntelligenceAdapter:
    name = "azure-document-intelligence"

    def extract(self, content: bytes) -> dict[str, Any]:
        settings = get_settings()
        if not settings.azure_document_intelligence_endpoint or not settings.azure_document_intelligence_key:
            raise CloudProviderDisabledError(
                "AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT and AZURE_DOCUMENT_INTELLIGENCE_KEY are required"
            )
        raise CloudProviderDisabledError("Azure Document Intelligence live call is not enabled until organization cloud consent is configured")


class MistralOCRAdapter:
    name = "mistral-ocr"

    def extract(self, content: bytes) -> dict[str, Any]:
        settings = get_settings()
        if not settings.mistral_api_key or not settings.mistral_ocr_model:
            raise CloudProviderDisabledError("MISTRAL_API_KEY and MISTRAL_OCR_MODEL are required")
        raise CloudProviderDisabledError("Mistral OCR live call is not enabled until organization cloud consent is configured")

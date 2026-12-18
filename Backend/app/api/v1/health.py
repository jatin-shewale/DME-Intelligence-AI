from fastapi import APIRouter
from app.core.config import get_settings
from app.integrations.llm.registry import ProviderConfigurationError, ProviderRegistry

router = APIRouter(tags=["health"])


@router.get("/api/v1/health")
def health():
    return {"status": "ok", "database": "configured"}


@router.get("/api/v1/health/ready")
def ready():
    return {"status": "ready"}


@router.get("/api/v1/health/providers")
def providers():
    settings = get_settings()
    llm_status = {"provider": settings.llm_provider, "status": "not_checked"}
    try:
        llm_status = ProviderRegistry().llm().health()
    except ProviderConfigurationError as exc:
        llm_status = {"provider": settings.llm_provider, "status": "configuration_error", "message": str(exc)}
    except Exception as exc:
        llm_status = {"provider": settings.llm_provider, "status": "unavailable", "message": type(exc).__name__}
    return {
        "llm": llm_status,
        "ocr": {"provider": settings.ocr_provider, "status": "local" if settings.ocr_provider in {"local", "tesseract"} else "requires_configuration"},
        "storage": {"status": "local"},
        "vector": {"status": "optional"},
    }

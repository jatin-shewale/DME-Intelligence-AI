from abc import ABC, abstractmethod
from typing import Any

import httpx

from app.core.config import get_settings


class ProviderConfigurationError(RuntimeError):
    pass


class CloudPHIProcessingDisabledError(RuntimeError):
    pass


class TextProvider(ABC):
    @abstractmethod
    def health(self) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def generate(self, prompt: str) -> str:
        raise NotImplementedError


class LocalOllamaAdapter(TextProvider):
    def __init__(self) -> None:
        settings = get_settings()
        self.base_url = settings.local_llm_base_url.rstrip("/")
        self.model = settings.local_llm_model

    def health(self) -> dict[str, Any]:
        if not self.model:
            raise ProviderConfigurationError("LOCAL_LLM_MODEL is required for local LLM provider")
        try:
            with httpx.Client(timeout=3.0) as client:
                response = client.get(f"{self.base_url}/api/tags")
            return {"status": "ok" if response.status_code == 200 else "unavailable", "provider": "ollama"}
        except httpx.HTTPError:
            return {"status": "unavailable", "provider": "ollama"}

    def generate(self, prompt: str) -> str:
        if not self.model:
            raise ProviderConfigurationError("LOCAL_LLM_MODEL is required")
        with httpx.Client(timeout=120.0) as client:
            response = client.post(
                f"{self.base_url}/api/generate",
                json={"model": self.model, "prompt": prompt, "stream": False},
            )
            response.raise_for_status()
            return response.json()["response"]


class OpenAIAdapter(TextProvider):
    def __init__(self) -> None:
        settings = get_settings()
        self.api_key = settings.openai_api_key
        self.model = settings.openai_model

    def health(self) -> dict[str, Any]:
        if not self.api_key or not self.model:
            raise ProviderConfigurationError("OPENAI_API_KEY and OPENAI_MODEL are required")
        return {"status": "configured", "provider": "openai", "model": self.model}

    def generate(self, prompt: str) -> str:
        if not self.api_key or not self.model:
            raise ProviderConfigurationError("OPENAI_API_KEY and OPENAI_MODEL are required")
        with httpx.Client(timeout=120.0) as client:
            response = client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                json={"model": self.model, "messages": [{"role": "user", "content": prompt}]},
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]


class GeminiAdapter(TextProvider):
    def __init__(self) -> None:
        settings = get_settings()
        self.api_key = settings.gemini_api_key
        self.model = settings.gemini_model

    def health(self) -> dict[str, Any]:
        if not self.api_key or not self.model:
            raise ProviderConfigurationError("GEMINI_API_KEY and GEMINI_MODEL are required")
        return {"status": "configured", "provider": "gemini", "model": self.model}

    def generate(self, prompt: str) -> str:
        if not self.api_key or not self.model:
            raise ProviderConfigurationError("GEMINI_API_KEY and GEMINI_MODEL are required")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        with httpx.Client(timeout=120.0) as client:
            response = client.post(
                url,
                params={"key": self.api_key},
                json={"contents": [{"parts": [{"text": prompt}]}]},
            )
            response.raise_for_status()
            return response.json()["candidates"][0]["content"]["parts"][0]["text"]


class ProviderRegistry:
    def llm(self) -> TextProvider:
        settings = get_settings()
        if settings.llm_provider.lower() == "openai":
            if not settings.allow_cloud_phi_processing:
                raise CloudPHIProcessingDisabledError(
                    "Cloud LLM document processing is disabled. Set ALLOW_CLOUD_PHI_PROCESSING=true only after organization approval."
                )
            return OpenAIAdapter()
        if settings.llm_provider.lower() == "gemini":
            if not settings.allow_cloud_phi_processing:
                raise CloudPHIProcessingDisabledError(
                    "Cloud LLM document processing is disabled. Set ALLOW_CLOUD_PHI_PROCESSING=true only after organization approval."
                )
            return GeminiAdapter()
        if settings.llm_provider.lower() in {"local", "ollama"}:
            return LocalOllamaAdapter()
        raise ProviderConfigurationError(f"Unsupported LLM_PROVIDER: {settings.llm_provider}")

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    app_secret_key: str = "change-this-in-a-real-deployment"
    database_url: str = "sqlite:///./dme.db"
    redis_url: str = "redis://localhost:6379/0"
    qdrant_url: str = "http://localhost:6333"
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "dmeadmin"
    minio_secret_key: str = "change-me"
    llm_provider: str = "local"
    local_llm_base_url: str = "http://localhost:11434"
    local_llm_model: str = "qwen2.5:3b"
    openai_api_key: str = ""
    openai_model: str = ""
    gemini_api_key: str = ""
    gemini_model: str = ""
    allow_cloud_phi_processing: bool = False
    ocr_provider: str = "local"
    ocr_fallback_provider: str = "tesseract"
    azure_document_intelligence_endpoint: str = ""
    azure_document_intelligence_key: str = ""
    mistral_api_key: str = ""
    mistral_ocr_model: str = ""
    vision_provider: str = "local"
    qwen3_vl_model: str = ""
    embedding_provider: str = "local"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    vector_db_provider: str = "qdrant"
    reranker_provider: str = "disabled"
    cohere_api_key: str = ""
    cohere_rerank_model: str = ""
    storage_provider: str = "local"
    aws_region: str = "us-east-1"
    aws_s3_bucket: str = ""
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173,http://127.0.0.1:5173"
    max_upload_mb: int = 25

    @property
    def cors_origin_list(self) -> list[str]:
        origins = [item.strip() for item in self.cors_origins.split(",") if item.strip()]
        if self.app_env == "development":
            origins.extend(
                [
                    "http://localhost:5173",
                    "http://127.0.0.1:5173",
                    "http://localhost:3000",
                    "http://127.0.0.1:3000",
                ]
            )
        return list(dict.fromkeys(origins))


@lru_cache
def get_settings() -> Settings:
    return Settings()

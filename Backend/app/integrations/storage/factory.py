from app.core.config import get_settings
from app.integrations.storage.local import LocalStorage
from app.integrations.storage.s3 import S3Storage
from app.integrations.storage.minio import MinIOStorage


def get_storage():
    settings = get_settings()
    if settings.storage_provider.lower() == "s3":
        return S3Storage()
    if settings.storage_provider.lower() == "minio":
        return MinIOStorage()
    return LocalStorage()

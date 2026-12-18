from uuid import uuid4

from minio import Minio

from app.core.config import get_settings


class MinIOStorage:
    def __init__(self) -> None:
        settings = get_settings()
        if not settings.minio_access_key or not settings.minio_secret_key:
            raise RuntimeError("MINIO_ACCESS_KEY and MINIO_SECRET_KEY are required")
        self.client = Minio(
            settings.minio_endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=False,
        )
        self.bucket = "dme-documents"
        if not self.client.bucket_exists(self.bucket):
            self.client.make_bucket(self.bucket)

    def save(self, organization_id: str, filename: str, content: bytes) -> str:
        from io import BytesIO
        key = f"{organization_id}/{uuid4()}-{filename}"
        self.client.put_object(self.bucket, key, BytesIO(content), len(content))
        return key

    def read(self, key: str) -> bytes:
        response = self.client.get_object(self.bucket, key)
        try:
            return response.read()
        finally:
            response.close()

    def delete(self, key: str) -> None:
        self.client.remove_object(self.bucket, key)

from typing import Any

import boto3

from app.core.config import get_settings


class S3Storage:
    def __init__(self) -> None:
        settings = get_settings()
        missing = [
            name
            for name, value in (
                ("AWS_S3_BUCKET", settings.aws_s3_bucket),
                ("AWS_ACCESS_KEY_ID", settings.aws_access_key_id),
                ("AWS_SECRET_ACCESS_KEY", settings.aws_secret_access_key),
            )
            if not value
        ]
        if missing:
            raise RuntimeError(f"Missing S3 configuration: {', '.join(missing)}")
        self.bucket = settings.aws_s3_bucket
        self.client = boto3.client(
            "s3",
            region_name=settings.aws_region,
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
        )

    def save(self, organization_id: str, filename: str, content: bytes) -> str:
        from pathlib import PurePosixPath
        key = f"{organization_id}/{filename}"
        self.client.put_object(Bucket=self.bucket, Key=key, Body=content)
        return key

    def read(self, key: str) -> bytes:
        response = self.client.get_object(Bucket=self.bucket, Key=key)
        return response["Body"].read()

    def delete(self, key: str) -> None:
        self.client.delete_object(Bucket=self.bucket, Key=key)

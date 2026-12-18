from datetime import datetime, timedelta, timezone
from uuid import uuid4

from argon2 import PasswordHasher
from jose import JWTError, jwt

from app.core.config import get_settings


password_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return password_hasher.verify(password_hash, password)
    except Exception:
        return False


def create_access_token(subject: str, organization_id: str) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject,
        "org": organization_id,
        "iat": int(now.timestamp()),
        "exp": now + timedelta(minutes=30),
        "jti": str(uuid4()),
        "type": "access",
    }
    return jwt.encode(payload, settings.app_secret_key, algorithm="HS256")


def decode_token(token: str) -> dict:
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.app_secret_key, algorithms=["HS256"])
    except JWTError as exc:
        raise ValueError("Invalid or expired JWT") from exc
    if payload.get("type") != "access":
        raise ValueError("Invalid token type")
    return payload

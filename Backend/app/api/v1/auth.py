import hashlib
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.security import create_access_token, hash_password, verify_password
from app.core.tenant import current_context
from app.models.core_models import Organization, RefreshToken, User
from app.schemas.schemas import LoginRequest, RegisterRequest, TokenOut

router = APIRouter(prefix="/api/v1/auth", tags=["authentication"])


@router.post("/register", status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(Organization).filter(Organization.slug == payload.organization_slug).first():
        raise HTTPException(status_code=409, detail="Organization slug already exists")
    organization = Organization(name=payload.organization_name, slug=payload.organization_slug)
    db.add(organization)
    db.flush()
    if db.query(User).filter_by(organization_id=organization.id, email=payload.email.lower()).first():
        raise HTTPException(status_code=409, detail="Email already exists")
    user = User(
        organization_id=organization.id,
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
        full_name=payload.full_name,
        role="administrator",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "email": user.email, "organization_id": organization.id}


def issue_tokens(db: Session, user: User) -> TokenOut:
    refresh = str(uuid4())
    token_hash = hashlib.sha256(refresh.encode()).hexdigest()
    db.add(RefreshToken(user_id=user.id, token_hash=token_hash, expires_at=datetime.now(timezone.utc) + timedelta(days=30)))
    db.commit()
    return TokenOut(access_token=create_access_token(user.id, user.organization_id), refresh_token=refresh)


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower(), User.deleted_at.is_(None)).first()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is inactive")
    return issue_tokens(db, user)


@router.post("/refresh")
def refresh(refresh_token: str, db: Session = Depends(get_db)):
    token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()
    record = db.query(RefreshToken).filter_by(token_hash=token_hash).first()
    if record is None or record.revoked_at is not None or record.expires_at.replace(tzinfo=timezone.utc) <= datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    record.revoked_at = datetime.now(timezone.utc)
    db.flush()
    user = db.get(User, record.user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    return issue_tokens(db, user)


@router.post("/logout")
def logout(refresh_token: str, db: Session = Depends(get_db)):
    token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()
    record = db.query(RefreshToken).filter_by(token_hash=token_hash).first()
    if record:
        record.revoked_at = datetime.now(timezone.utc)
        db.commit()
    return {"detail": "Logged out"}


@router.get("/me")
def me(context=Depends(current_context)):
    user, organization_id = context
    return {"id": user.id, "email": user.email, "full_name": user.full_name, "role": user.role, "organization_id": organization_id}

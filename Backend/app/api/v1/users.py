from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.tenant import current_context
from app.models.core_models import User
from app.core.security import hash_password
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/v1/users", tags=["users"])


class CreateUser(BaseModel):
    email: str
    password: str = Field(min_length=12)
    full_name: str
    role: str = "viewer"


@router.get("")
def list_users(db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    return db.query(User).filter_by(organization_id=organization_id, deleted_at=None).all()


@router.post("", status_code=201)
def create_user(payload: CreateUser, db: Session = Depends(get_db), context=Depends(current_context)):
    current, organization_id = context
    if current.role != "administrator":
        raise HTTPException(403, "Administrator role required")
    if db.query(User).filter_by(organization_id=organization_id, email=payload.email.lower()).first():
        raise HTTPException(409, "Email already exists")
    user = User(
        organization_id=organization_id,
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
        full_name=payload.full_name,
        role=payload.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

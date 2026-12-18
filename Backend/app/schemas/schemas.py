from typing import Any
from pydantic import BaseModel, Field


class Message(BaseModel):
    detail: str


class OrganizationCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    slug: str = Field(min_length=2, max_length=100)


class OrganizationOut(BaseModel):
    id: str
    name: str
    slug: str
    model_config = {"from_attributes": True}


class RegisterRequest(BaseModel):
    organization_name: str
    organization_slug: str
    email: str
    password: str = Field(min_length=12)
    full_name: str


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: str
    email: str
    full_name: str
    role: str
    is_active: bool
    model_config = {"from_attributes": True}


class PatientCreate(BaseModel):
    first_name: str
    middle_name: str | None = None
    last_name: str
    date_of_birth: str | None = None
    address: dict[str, Any] | None = None
    phone: str | None = None
    member_id: str | None = None


class ProviderCreate(BaseModel):
    name: str
    npi: str | None = None
    organization_name: str | None = None
    address: dict[str, Any] | None = None
    specialty: str | None = None


class CaseCreate(BaseModel):
    patient_id: str
    provider_id: str | None = None
    case_number: str
    data: dict[str, Any] | None = None


class CasePatch(BaseModel):
    status: str | None = None
    provider_id: str | None = None
    data: dict[str, Any] | None = None


class PolicyIngest(BaseModel):
    title: str
    content: str
    payer_id: str | None = None
    source_url: str | None = None
    effective_date: str | None = None
    jurisdiction: str | None = None
    equipment_category: str | None = None
    hcpcs_codes: list[str] | None = None
    synthetic_marked: bool = False


class ReviewDecision(BaseModel):
    decision: str
    reason: str | None = None


class CommentCreate(BaseModel):
    comment: str

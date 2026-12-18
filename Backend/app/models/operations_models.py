import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.models.core_models import TimestampMixin, SoftDeleteMixin, uuid_value


class DMECase(TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "dme_cases"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_value)
    organization_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    patient_id: Mapped[str] = mapped_column(ForeignKey("patients.id"), index=True)
    provider_id: Mapped[str | None] = mapped_column(ForeignKey("providers.id"), nullable=True)
    case_number: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="not_started", index=True)
    data: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    __table_args__ = (UniqueConstraint("organization_id", "case_number", name="uq_case_org_number"),)


class Document(TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "documents"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_value)
    organization_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    case_id: Mapped[str | None] = mapped_column(ForeignKey("dme_cases.id"), index=True, nullable=True)
    filename: Mapped[str] = mapped_column(String(255))
    mime_type: Mapped[str] = mapped_column(String(100))
    size_bytes: Mapped[int] = mapped_column(Integer)
    sha256: Mapped[str] = mapped_column(String(64), index=True)
    storage_key: Mapped[str] = mapped_column(String(500))
    status: Mapped[str] = mapped_column(String(50), default="uploaded", index=True)
    classification: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    extraction: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    processing_error: Mapped[str | None] = mapped_column(Text, nullable=True)


class DocumentProcessingJob(TimestampMixin, Base):
    __tablename__ = "document_processing_jobs"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_value)
    organization_id: Mapped[str] = mapped_column(String(36), index=True)
    document_id: Mapped[str] = mapped_column(ForeignKey("documents.id"), index=True)
    status: Mapped[str] = mapped_column(String(50), default="queued")
    attempt_count: Mapped[int] = mapped_column(Integer, default=0)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)


class Equipment(TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "equipment"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_value)
    organization_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255))
    category: Mapped[str] = mapped_column(String(100), index=True)
    hcpcs_code: Mapped[str | None] = mapped_column(String(20), index=True, nullable=True)
    catalog_version: Mapped[str] = mapped_column(String(50), default="synthetic-v1")
    metadata_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class WorkflowExecution(TimestampMixin, Base):
    __tablename__ = "workflow_executions"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_value)
    organization_id: Mapped[str] = mapped_column(String(36), index=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("dme_cases.id"), index=True)
    status: Mapped[str] = mapped_column(String(50), default="not_started", index=True)
    current_node: Mapped[str | None] = mapped_column(String(100), nullable=True)
    state_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    version: Mapped[int] = mapped_column(Integer, default=1)


class HumanReview(TimestampMixin, Base):
    __tablename__ = "human_reviews"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_value)
    organization_id: Mapped[str] = mapped_column(String(36), index=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("dme_cases.id"), index=True)
    execution_id: Mapped[str | None] = mapped_column(ForeignKey("workflow_executions.id"), nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="pending", index=True)
    findings: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    comments: Mapped[list | None] = mapped_column(JSON, nullable=True)
    assigned_to: Mapped[str | None] = mapped_column(String(36), nullable=True)


class Approval(TimestampMixin, Base):
    __tablename__ = "approvals"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_value)
    organization_id: Mapped[str] = mapped_column(String(36), index=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("dme_cases.id"), index=True)
    reviewer_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    decision: Mapped[str] = mapped_column(String(20))
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)

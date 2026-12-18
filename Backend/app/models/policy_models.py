from sqlalchemy import Date, ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.models.core_models import TimestampMixin, SoftDeleteMixin, uuid_value


class Payer(TimestampMixin, Base):
    __tablename__ = "payers"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_value)
    name: Mapped[str] = mapped_column(String(255), unique=True)
    payer_type: Mapped[str] = mapped_column(String(50))


class PolicyDocument(TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "policy_documents"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_value)
    organization_id: Mapped[str] = mapped_column(String(36), index=True)
    payer_id: Mapped[str | None] = mapped_column(ForeignKey("payers.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(255))
    version: Mapped[str] = mapped_column(String(50), default="1")
    status: Mapped[str] = mapped_column(String(50), default="draft", index=True)
    source_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    effective_date: Mapped[str | None] = mapped_column(String(10), nullable=True)
    jurisdiction: Mapped[str | None] = mapped_column(String(100), nullable=True)
    equipment_category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    hcpcs_codes: Mapped[list | None] = mapped_column(JSON, nullable=True)
    content: Mapped[str] = mapped_column(Text)
    synthetic_marked: Mapped[bool] = mapped_column(default=False)
    content_checksum: Mapped[str] = mapped_column(String(64), index=True)
    provenance: Mapped[dict | None] = mapped_column(JSON, nullable=True)

import logging
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.db import SessionLocal
from app.document_processing.service import parse_document
from app.integrations.storage.local import LocalStorage
from app.models.operations_models import Document, DocumentProcessingJob
from app.agents.document_classifier.agent import DocumentClassificationAgent


logger = logging.getLogger(__name__)
storage = LocalStorage()


def process_document_record(
    db: Session,
    document: Document,
    job: DocumentProcessingJob | None = None,
) -> dict:
    if job is not None:
        job.status = "processing"
        job.started_at = datetime.now(timezone.utc)
        job.attempt_count += 1
    document.status = "processing"
    db.commit()
    try:
        extracted = parse_document(document.filename, storage.read(document.storage_key))
        classification = DocumentClassificationAgent().execute({"text": extracted["text"]})
        document.extraction = extracted
        classification_output = dict(classification.output)
        if (document.classification or {}).get("synthetic"):
            classification_output["synthetic"] = True
        document.classification = classification_output
        document.status = "processed"
        document.processing_error = None
        if job is not None:
            job.status = "completed"
            job.completed_at = datetime.now(timezone.utc)
            job.error = None
        db.commit()
        return {
            "document_id": document.id,
            "classification": classification_output,
            "extraction": extracted,
        }
    except Exception as exc:
        document.status = "failed"
        document.processing_error = f"{type(exc).__name__}: {exc}"
        if job is not None:
            job.status = "failed"
            job.completed_at = datetime.now(timezone.utc)
            job.error = f"{type(exc).__name__}: {exc}"
        db.commit()
        logger.error(
            "document_processing_failed",
            extra={"document_id": document.id, "organization_id": document.organization_id, "error_type": type(exc).__name__},
        )
        raise


def process_document_job(document_id: str, organization_id: str, job_id: str) -> None:
    db = SessionLocal()
    try:
        document = db.query(Document).filter_by(
            id=document_id,
            organization_id=organization_id,
        ).first()
        job = db.query(DocumentProcessingJob).filter_by(
            id=job_id,
            organization_id=organization_id,
            document_id=document_id,
        ).first()
        if document is None or job is None:
            logger.error(
                "document_job_record_missing",
                extra={"document_id": document_id, "organization_id": organization_id, "job_id": job_id},
            )
            return
        process_document_record(db, document, job)
    finally:
        db.close()

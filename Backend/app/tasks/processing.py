from app.tasks.celery_app import celery_app
from app.services.document_service import process_document_job


@celery_app.task(bind=True, max_retries=3)
def process_document(self, organization_id: str, document_id: str) -> dict:
    from app.core.db import SessionLocal
    from app.models.operations_models import DocumentProcessingJob

    db = SessionLocal()
    try:
        job = (
            db.query(DocumentProcessingJob)
            .filter_by(organization_id=organization_id, document_id=document_id, status="queued")
            .order_by(DocumentProcessingJob.created_at.asc())
            .first()
        )
        if job is None:
            return {"organization_id": organization_id, "document_id": document_id, "status": "no_queued_job"}
        job_id = job.id
    finally:
        db.close()
    process_document_job(document_id, organization_id, job_id)
    return {"organization_id": organization_id, "document_id": document_id, "status": "completed"}

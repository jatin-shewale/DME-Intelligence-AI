from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.tenant import current_context
from app.models.operations_models import Document, DocumentProcessingJob
from app.services.document_service import process_document_record

router = APIRouter(prefix="/api/v1/extraction", tags=["extraction"])


@router.post("/{document_id}/run")
def run_extraction(document_id: str, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    document = db.query(Document).filter_by(id=document_id, organization_id=organization_id).first()
    if document is None:
        raise HTTPException(404, "Document not found")
    job = db.query(DocumentProcessingJob).filter_by(document_id=document.id).order_by(DocumentProcessingJob.created_at.desc()).first()
    try:
        return process_document_record(db, document, job)
    except Exception as exc:
        raise HTTPException(422, f"Document processing failed: {type(exc).__name__}") from exc


@router.get("/{document_id}/results")
def extraction_results(document_id: str, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    document = db.query(Document).filter_by(id=document_id, organization_id=organization_id).first()
    if document is None:
        raise HTTPException(404, "Document not found")
    return {"classification": document.classification, "extraction": document.extraction}

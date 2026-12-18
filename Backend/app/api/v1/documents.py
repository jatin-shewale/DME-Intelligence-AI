import hashlib
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.db import get_db
from app.core.tenant import current_context
from app.integrations.storage.local import LocalStorage
from app.models.operations_models import DMECase, Document, DocumentProcessingJob
from app.services.document_service import process_document_job

router = APIRouter(prefix="/api/v1/documents", tags=["documents"])
storage = LocalStorage()

ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".tiff", ".docx", ".txt"}
PDF_SIGNATURE = b"%PDF"


@router.post("/upload", status_code=202)
async def upload_document(case_id: str, background_tasks: BackgroundTasks, file: UploadFile = File(...), db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    case = db.query(DMECase).filter_by(
        id=case_id,
        organization_id=organization_id,
        deleted_at=None,
    ).first()
    if case is None:
        raise HTTPException(404, "Case not found")
    content = await file.read()
    settings = get_settings()
    if len(content) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, "File exceeds configured maximum size")
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(415, "Unsupported file type")
    if suffix == ".pdf" and not content.startswith(PDF_SIGNATURE):
        raise HTTPException(415, "Invalid PDF file signature")
    digest = hashlib.sha256(content).hexdigest()
    existing = db.query(Document).filter_by(organization_id=organization_id, sha256=digest).first()
    if existing:
        return {"detail": "Duplicate upload; existing document returned", "document_id": existing.id, "duplicate": True}
    key = storage.save(organization_id, file.filename or "upload", content)
    document = Document(
        organization_id=organization_id,
        case_id=case_id,
        filename=Path(file.filename or "upload").name,
        mime_type=file.content_type or "application/octet-stream",
        size_bytes=len(content),
        sha256=digest,
        storage_key=key,
        status="uploaded",
    )
    db.add(document)
    db.flush()
    job = DocumentProcessingJob(organization_id=organization_id, document_id=document.id)
    db.add(job)
    db.commit()
    db.refresh(document)
    background_tasks.add_task(process_document_job, document.id, organization_id, job.id)
    return {"document_id": document.id, "job_id": job.id, "status": "queued", "duplicate": False}


@router.get("")
def list_documents(db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    return db.query(Document).filter(Document.organization_id == organization_id, Document.deleted_at.is_(None)).all()


@router.get("/{document_id}")
def get_document(document_id: str, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    document = db.query(Document).filter_by(id=document_id, organization_id=organization_id).first()
    if document is None:
        raise HTTPException(404, "Document not found")
    return document


@router.post("/{document_id}/reprocess")
def reprocess_document(
    document_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    context=Depends(current_context),
):
    _, organization_id = context
    document = db.query(Document).filter_by(id=document_id, organization_id=organization_id).first()
    if document is None:
        raise HTTPException(404, "Document not found")
    job = DocumentProcessingJob(organization_id=organization_id, document_id=document.id)
    db.add(job)
    db.commit()
    db.refresh(job)
    background_tasks.add_task(process_document_job, document.id, organization_id, job.id)
    return {"job_id": job.id, "status": "queued"}


@router.get("/{document_id}/download")
def download_document(document_id: str, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    document = db.query(Document).filter_by(id=document_id, organization_id=organization_id).first()
    if document is None:
        raise HTTPException(404, "Document not found")
    try:
        content = storage.read(document.storage_key)
    except FileNotFoundError as exc:
        raise HTTPException(404, "Stored document not found") from exc
    return Response(content=content, media_type=document.mime_type, headers={"Content-Disposition": f'attachment; filename="{document.filename}"'})


@router.get("/{document_id}/pages")
def document_pages(document_id: str, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    document = db.query(Document).filter_by(id=document_id, organization_id=organization_id).first()
    if document is None:
        raise HTTPException(404, "Document not found")
    extraction = document.extraction or {}
    return {"document_id": document_id, "pages": extraction.get("pages", [])}


@router.delete("/{document_id}", status_code=204)
def delete_document(document_id: str, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    document = db.query(Document).filter_by(id=document_id, organization_id=organization_id).first()
    if document is None:
        raise HTTPException(404, "Document not found")
    from datetime import datetime, timezone
    document.deleted_at = datetime.now(timezone.utc)
    document.status = "deleted"
    db.commit()

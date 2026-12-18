from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.api.v1.assessment import get_report
from app.core.db import get_db
from app.core.tenant import current_context
from app.services.report_service import ReportService

router = APIRouter(prefix="/api/v1/cases", tags=["reports"])
service = ReportService()


@router.get("/{case_id}/report/{format}")
def export_report(case_id: str, format: str, db: Session = Depends(get_db), context=Depends(current_context)):
    report = get_report(case_id, db, context)
    if format == "json":
        content = service.json_report(report)
        media_type = "application/json"
    elif format == "pdf":
        content = service.pdf_report(report)
        media_type = "application/pdf"
    elif format == "docx":
        content = service.docx_report(report)
        media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    else:
        raise HTTPException(422, "Format must be json, pdf, or docx")
    return Response(content=content, media_type=media_type)

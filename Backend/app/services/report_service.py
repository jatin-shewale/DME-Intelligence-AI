import json
from io import BytesIO
from typing import Any

from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


class ReportService:
    def json_report(self, report: dict[str, Any]) -> bytes:
        return json.dumps(report, indent=2).encode("utf-8")

    def pdf_report(self, report: dict[str, Any]) -> bytes:
        buffer = BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter
        y = height - 60
        pdf.setFont("Helvetica-Bold", 14)
        pdf.drawString(50, y, "DME Case Assessment")
        y -= 30
        pdf.setFont("Helvetica", 9)
        for line in json.dumps(report, indent=2).splitlines():
            if y < 40:
                pdf.showPage()
                y = height - 40
                pdf.setFont("Helvetica", 9)
            pdf.drawString(50, y, line[:105])
            y -= 12
        pdf.save()
        return buffer.getvalue()

    def docx_report(self, report: dict[str, Any]) -> bytes:
        document = Document()
        document.add_heading("DME Case Assessment", level=1)
        document.add_paragraph(report.get("disclaimer", ""))
        for line in json.dumps(report, indent=2).splitlines():
            document.add_paragraph(line)
        buffer = BytesIO()
        document.save(buffer)
        return buffer.getvalue()

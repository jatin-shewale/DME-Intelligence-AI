from io import BytesIO
from pathlib import Path
from typing import Any

import fitz
from docx import Document as WordDocument

from app.core.config import get_settings


class OCRUnavailableError(RuntimeError):
    pass


def _tesseract_image(image: Any) -> tuple[str, list[dict[str, Any]], float | None]:
    try:
        import pytesseract
        from pytesseract import Output
    except ImportError as exc:
        raise OCRUnavailableError("Install pytesseract and the Tesseract executable to OCR scanned documents") from exc

    try:
        data = pytesseract.image_to_data(image, output_type=Output.DICT)
    except pytesseract.TesseractNotFoundError as exc:
        raise OCRUnavailableError(
            "Tesseract OCR is not installed or is not on PATH. Install Tesseract, then restart the backend."
        ) from exc

    words: list[str] = []
    boxes: list[dict[str, Any]] = []
    confidences: list[float] = []
    for index, word in enumerate(data["text"]):
        word = word.strip()
        if not word:
            continue
        words.append(word)
        try:
            confidence = float(data["conf"][index])
        except (TypeError, ValueError):
            confidence = -1
        if confidence >= 0:
            confidences.append(confidence / 100)
        boxes.append({
            "text": word,
            "x": data["left"][index],
            "y": data["top"][index],
            "width": data["width"][index],
            "height": data["height"][index],
        })
    confidence_score = sum(confidences) / len(confidences) if confidences else None
    return " ".join(words), boxes, confidence_score


def parse_document(filename: str, content: bytes) -> dict[str, Any]:
    suffix = Path(filename).suffix.lower()
    ocr_provider = get_settings().ocr_provider.lower()
    if ocr_provider not in {"local", "tesseract"}:
        raise RuntimeError(
            f"OCR_PROVIDER={ocr_provider} is configured, but this processing pipeline currently supports local PyMuPDF/Tesseract only"
        )
    pages: list[dict[str, Any]] = []
    provider = "local-parser"
    confidence: float | None = None

    if suffix == ".pdf":
        provider = "pymupdf"
        with fitz.open(stream=content, filetype="pdf") as pdf:
            for index, page in enumerate(pdf):
                text = page.get_text("text").strip()
                boxes: list[dict[str, Any]] = []
                if not text:
                    pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                    from PIL import Image
                    image = Image.open(BytesIO(pixmap.tobytes("png")))
                    text, boxes, page_confidence = _tesseract_image(image)
                    confidence = page_confidence if confidence is None else min(confidence, page_confidence or confidence)
                    provider = "pymupdf+tesseract"
                pages.append({"page": index + 1, "text": text, "boxes": boxes})
    elif suffix in {".png", ".jpg", ".jpeg", ".tiff"}:
        from PIL import Image
        provider = "tesseract"
        with Image.open(BytesIO(content)) as image:
            text, boxes, confidence = _tesseract_image(image)
        pages.append({"page": 1, "text": text, "boxes": boxes})
    elif suffix == ".docx":
        provider = "python-docx"
        document = WordDocument(BytesIO(content))
        lines = [paragraph.text.strip() for paragraph in document.paragraphs if paragraph.text.strip()]
        for table in document.tables:
            for row in table.rows:
                lines.append(" | ".join(cell.text.strip() for cell in row.cells))
        pages.append({"page": 1, "text": "\n".join(lines), "boxes": []})
    elif suffix == ".txt":
        provider = "utf-8-text"
        pages.append({"page": 1, "text": content.decode("utf-8-sig"), "boxes": []})
    else:
        raise ValueError(f"Unsupported document format: {suffix or 'no extension'}")

    text = "\n".join(page["text"] for page in pages)
    if not text.strip():
        raise ValueError("No readable text was extracted from the document")
    return {
        "text": text,
        "pages": pages,
        "provider": provider,
        "confidence": confidence,
    }

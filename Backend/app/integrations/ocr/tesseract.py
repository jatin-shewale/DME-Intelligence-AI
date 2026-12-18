from pathlib import Path

import pytesseract
from PIL import Image


class TesseractOCRProvider:
    name = "tesseract"

    def extract_image(self, path: str) -> dict:
        image = Image.open(path)
        text = pytesseract.image_to_string(image)
        return {
            "text": text,
            "pages": [{"page": 1, "text": text, "boxes": []}],
            "provider": self.name,
            "confidence": 0.75 if text.strip() else 0.0,
        }

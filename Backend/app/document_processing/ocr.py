from pathlib import Path

import fitz


class LocalPDFTextProvider:
    name = "local-pymupdf"

    def extract(self, path: str) -> dict:
        with fitz.open(path) as document:
            pages = [{"page": index + 1, "text": page.get_text("text"), "boxes": []} for index, page in enumerate(document)]
        full_text = "\n".join(page["text"] for page in pages)
        return {"text": full_text, "pages": pages, "provider": self.name, "confidence": 0.98 if full_text.strip() else 0.0}

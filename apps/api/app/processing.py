from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import fitz

from .database import Database, PageRecord
from .ocr import OCRClient
from .storage import FileStorage


class PDFPageLike(Protocol):
    number: int

    def get_text(self, option: str = "text") -> str:
        ...

    def get_pixmap(self, dpi: int = 300) -> fitz.Pixmap:
        ...


@dataclass
class PageResult:
    page_number: int
    status: str
    text: str | None
    source: str | None
    quality_flag: str | None
    error_message: str | None


class PageProcessor:
    def __init__(
        self,
        lm_client: OCRClient,
        tesseract_client: OCRClient,
        embedded_text_threshold: int = 20,
    ) -> None:
        self.lm_client = lm_client
        self.tesseract_client = tesseract_client
        self.embedded_text_threshold = embedded_text_threshold

    def extract(self, page: PDFPageLike) -> PageResult:
        page_number = page.number + 1
        embedded = (page.get_text("text") or "").strip()
        if len(embedded) >= self.embedded_text_threshold:
            return PageResult(
                page_number=page_number,
                status="succeeded",
                text=embedded,
                source="embedded_text",
                quality_flag="native_text",
                error_message=None,
            )

        image = page.get_pixmap(dpi=300)
        image_bytes = image.tobytes("png")
        lm_error = None
        try:
            lm_text = self.lm_client.extract_text(image_bytes).strip()
            if lm_text:
                return PageResult(
                    page_number=page_number,
                    status="succeeded",
                    text=lm_text,
                    source="glm_ocr",
                    quality_flag="ocr_model",
                    error_message=None,
                )
            lm_error = "LM Studio returned empty text"
        except Exception as exc:  # noqa: BLE001
            lm_error = f"LM Studio OCR failed: {exc}"

        try:
            tesseract_text = self.tesseract_client.extract_text(image_bytes).strip()
            if tesseract_text:
                return PageResult(
                    page_number=page_number,
                    status="succeeded",
                    text=tesseract_text,
                    source="fallback_ocr",
                    quality_flag="fallback",
                    error_message=None,
                )
            return PageResult(
                page_number=page_number,
                status="failed",
                text=None,
                source="failed",
                quality_flag="empty",
                error_message=f"{lm_error}; Tesseract returned empty text",
            )
        except Exception as exc:  # noqa: BLE001
            return PageResult(
                page_number=page_number,
                status="failed",
                text=None,
                source="failed",
                quality_flag="fallback_error",
                error_message=f"{lm_error}; Tesseract OCR failed: {exc}",
            )


class JobProcessor:
    def __init__(self, db: Database, storage: FileStorage, page_processor: PageProcessor) -> None:
        self.db = db
        self.storage = storage
        self.page_processor = page_processor

    def process(self, job_id: str) -> None:
        self.db.update_job_status(job_id, "processing")
        pdf_path = self.storage.upload_path(job_id)
        if not pdf_path.exists():
            self.db.update_job_status(job_id, "failed", error_message="Upload missing")
            return

        successes = 0
        failures = 0
        fatal_error: str | None = None
        try:
            with fitz.open(pdf_path) as doc:
                total_pages = len(doc)
                self.db.update_job_progress(job_id, total_pages, 0)
                for page in doc:
                    result = self.page_processor.extract(page)
                    if result.status == "succeeded":
                        successes += 1
                    else:
                        failures += 1
                    self.db.upsert_page(
                        job_id,
                        PageRecord(
                            page_number=result.page_number,
                            status=result.status,
                            text=result.text,
                            source=result.source,
                            quality_flag=result.quality_flag,
                            error_message=result.error_message,
                        ),
                    )
                    self.db.update_job_progress(job_id, total_pages, result.page_number)
        except Exception as exc:  # noqa: BLE001
            fatal_error = f"Job processing failed: {exc}"

        if fatal_error:
            self.db.update_job_status(job_id, "failed", fatal_error)
            return

        final_status = self._compute_final_status(successes, failures)
        self.db.update_job_status(job_id, final_status)
        if successes > 0:
            self._write_combined_text(job_id)

    def _compute_final_status(self, successes: int, failures: int) -> str:
        if successes == 0 and failures > 0:
            return "failed"
        if successes > 0 and failures > 0:
            return "partial_failed"
        return "completed"

    def _write_combined_text(self, job_id: str) -> None:
        pages = self.db.list_pages(job_id)
        lines: list[str] = []
        for page in pages:
            text = (page.get("text_content") or "").strip()
            if not text:
                continue
            lines.append(f"--- Page {page['page_number']} ---")
            lines.append(text)
            lines.append("")
        self.storage.artifact_text_path(job_id).write_text("\n".join(lines).strip() + "\n", encoding="utf-8")

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

import fitz
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from .config import Settings
from .database import Database
from .ocr import LMStudioOCRClient, OCRClient, TesseractOCRClient
from .processing import JobProcessor, PageProcessor
from .queue_worker import JobQueueWorker
from .storage import FileStorage


class AppContainer:
    def __init__(self, settings: Settings, lm_client: OCRClient | None = None, tesseract_client: OCRClient | None = None) -> None:
        self.settings = settings
        self.db = Database(settings.db_path)
        self.storage = FileStorage(settings.upload_dir, settings.artifact_dir)
        self.lm_client = lm_client or LMStudioOCRClient(
            settings.lmstudio_url,
            settings.lmstudio_timeout_seconds,
            settings.lmstudio_model,
        )
        self.tesseract_client = tesseract_client or TesseractOCRClient()
        self.page_processor = PageProcessor(
            lm_client=self.lm_client,
            tesseract_client=self.tesseract_client,
            embedded_text_threshold=settings.embedded_text_threshold,
        )
        self.job_processor = JobProcessor(self.db, self.storage, self.page_processor)
        self.worker = JobQueueWorker(self.job_processor)

    def init(self) -> None:
        self.storage.init()
        self.db.init()
        self.worker.start()

    def shutdown(self) -> None:
        self.worker.stop()


def _validate_pdf(file_bytes: bytes) -> None:
    try:
        fitz.open(stream=file_bytes, filetype="pdf").close()
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=f"Invalid PDF upload: {exc}") from exc


def create_app(
    settings: Settings | None = None,
    lm_client: OCRClient | None = None,
    tesseract_client: OCRClient | None = None,
) -> FastAPI:
    settings = settings or Settings.from_env()
    container = AppContainer(settings, lm_client=lm_client, tesseract_client=tesseract_client)
    app = FastAPI(title="GoatOCR API")
    app.state.container = container
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.cors_origin],
        allow_headers=["*"],
        allow_methods=["*"],
    )

    @app.on_event("startup")
    def _startup() -> None:
        app.state.container.init()

    @app.on_event("shutdown")
    def _shutdown() -> None:
        app.state.container.shutdown()

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/api/jobs")
    async def create_job(file: UploadFile = File(...)) -> dict[str, Any]:
        filename = file.filename or "upload.pdf"
        if not filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Only PDF uploads are supported")

        file_bytes = await file.read()
        if not file_bytes:
            raise HTTPException(status_code=400, detail="Uploaded file is empty")
        if len(file_bytes) > settings.max_upload_size_bytes:
            raise HTTPException(status_code=400, detail="Uploaded file exceeds the maximum supported size")

        try:
            with fitz.open(stream=file_bytes, filetype="pdf") as doc:
                page_count = len(doc)
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(status_code=400, detail=f"Invalid PDF upload: {exc}") from exc
        if page_count > settings.max_page_count:
            raise HTTPException(status_code=400, detail="Uploaded PDF exceeds the maximum supported page count")

        job_id = str(uuid.uuid4())
        container.db.create_job(job_id, filename)
        container.db.update_job_progress(job_id, page_count, 0)
        upload_path = container.storage.upload_path(job_id)
        upload_path.write_bytes(file_bytes)
        container.worker.enqueue(job_id)
        return {"id": job_id, "status": "queued", "filename": filename, "page_count": page_count, "completed_pages": 0}

    @app.get("/api/jobs")
    def list_jobs(limit: int = 20) -> list[dict[str, Any]]:
        jobs = container.db.list_jobs(limit=limit)
        return [_serialize_job(job, container.db.list_pages(job["id"])) for job in jobs]

    @app.get("/api/jobs/{job_id}")
    def get_job(job_id: str) -> dict[str, Any]:
        job, pages = container.db.get_job_with_pages(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")

        return _serialize_job(job, pages)

    @app.get("/api/jobs/{job_id}/result")
    def get_job_result(job_id: str) -> dict[str, Any]:
        job, pages = container.db.get_job_with_pages(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        return {
            "id": job["id"],
            "status": job["status"],
            "text": "\n\n".join((p["text_content"] or "").strip() for p in pages if (p["text_content"] or "").strip()),
            "pages": [
                {
                    "page_number": p["page_number"],
                    "status": p["status"],
                    "method": p["source"],
                    "text": p["text_content"],
                    "quality_flag": p["quality_flag"],
                    "error_message": p["error_message"],
                }
                for p in pages
            ],
        }

    @app.get("/api/jobs/{job_id}/download.txt")
    def download_text(job_id: str) -> FileResponse:
        job = container.db.get_job(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        artifact_path = Path(container.storage.artifact_text_path(job_id))
        if not artifact_path.exists():
            raise HTTPException(status_code=404, detail="Text artifact not available yet")
        return FileResponse(artifact_path, media_type="text/plain", filename=f"{job_id}.txt")

    return app


def _serialize_job(job: dict[str, Any], pages: list[dict[str, Any]]) -> dict[str, Any]:
    page_count = int(job.get("page_count") or len(pages))
    completed_pages = int(job.get("completed_pages") or len(pages))
    succeeded_pages = len([p for p in pages if p["status"] == "succeeded"])
    failed_pages = len([p for p in pages if p["status"] == "failed"])
    progress = int((completed_pages / page_count) * 100) if page_count > 0 else 0
    return {
        "id": job["id"],
        "filename": job["filename"],
        "status": job["status"],
        "page_count": page_count,
        "completed_pages": completed_pages,
        "progress": progress,
        "error_message": job["error_message"],
        "created_at": job["created_at"],
        "updated_at": job["updated_at"],
        "summary": {
            "total_pages": page_count,
            "succeeded_pages": succeeded_pages,
            "failed_pages": failed_pages,
        },
    }


app = create_app()

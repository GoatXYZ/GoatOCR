from __future__ import annotations

import time
from pathlib import Path

import fitz
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


class StubOCRClient:
    def __init__(self, responses: list[str] | None = None, errors: list[Exception] | None = None) -> None:
        self.responses = responses or []
        self.errors = errors or []
        self.calls = 0

    def extract_text(self, image_png_bytes: bytes) -> str:
        self.calls += 1
        if self.errors:
            err = self.errors.pop(0)
            raise err
        if self.responses:
            return self.responses.pop(0)
        return ""


def make_pdf(path: Path, page_texts: list[str]) -> None:
    doc = fitz.open()
    for text in page_texts:
        page = doc.new_page()
        if text:
            page.insert_text((72, 72), text)
    doc.save(path)
    doc.close()


@pytest.fixture
def app_factory(tmp_path: Path):
    def _build(lm_client=None, tesseract_client=None, max_page_count: int = 100):
        settings = Settings(
            data_dir=tmp_path / "data",
            db_path=tmp_path / "data" / "goatocr.sqlite",
            upload_dir=tmp_path / "data" / "uploads",
            artifact_dir=tmp_path / "data" / "artifacts",
            lmstudio_url="http://example.invalid",
            lmstudio_model="glm-ocr",
            lmstudio_timeout_seconds=5,
            embedded_text_threshold=20,
            max_upload_size_bytes=5 * 1024 * 1024,
            max_page_count=max_page_count,
            cors_origin="http://localhost:3000",
        )
        return create_app(settings=settings, lm_client=lm_client, tesseract_client=tesseract_client)

    return _build


@pytest.fixture
def client(app_factory):
    app = app_factory(lm_client=StubOCRClient(), tesseract_client=StubOCRClient())
    with TestClient(app) as c:
        yield c


def wait_for_terminal_status(client: TestClient, job_id: str, timeout_seconds: float = 5) -> str:
    start = time.time()
    while time.time() - start < timeout_seconds:
        resp = client.get(f"/api/jobs/{job_id}")
        if resp.status_code != 200:
            time.sleep(0.05)
            continue
        status = resp.json()["status"]
        if status in {"completed", "partial_failed", "failed"}:
            return status
        time.sleep(0.05)
    raise TimeoutError(f"Job {job_id} did not reach terminal state")

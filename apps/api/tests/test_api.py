from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from tests.conftest import StubOCRClient, make_pdf, wait_for_terminal_status


def test_rejects_non_pdf_upload(client: TestClient) -> None:
    response = client.post("/api/jobs", files={"file": ("notes.txt", b"hello", "text/plain")})
    assert response.status_code == 400
    assert "PDF" in response.json()["detail"]


def test_rejects_pdf_above_page_limit(app_factory, tmp_path: Path) -> None:
    app = app_factory(lm_client=StubOCRClient(), tesseract_client=StubOCRClient(), max_page_count=1)
    pdf_path = tmp_path / "too-many-pages.pdf"
    make_pdf(pdf_path, ["first page", "second page"])

    with TestClient(app) as client:
        with pdf_path.open("rb") as handle:
            response = client.post("/api/jobs", files={"file": ("too-many-pages.pdf", handle, "application/pdf")})

    assert response.status_code == 400
    assert "page count" in response.json()["detail"]


def test_embedded_text_completes_job(client: TestClient, tmp_path: Path) -> None:
    pdf_path = tmp_path / "embedded.pdf"
    make_pdf(pdf_path, ["This page contains enough embedded text to skip OCR entirely."])

    with pdf_path.open("rb") as handle:
        create_response = client.post("/api/jobs", files={"file": ("embedded.pdf", handle, "application/pdf")})

    job_id = create_response.json()["id"]
    assert wait_for_terminal_status(client, job_id) == "completed"

    job_response = client.get(f"/api/jobs/{job_id}")
    result_response = client.get(f"/api/jobs/{job_id}/result")
    download_response = client.get(f"/api/jobs/{job_id}/download.txt")

    assert job_response.json()["progress"] == 100
    assert result_response.json()["pages"][0]["method"] == "embedded_text"
    assert "skip OCR entirely" in result_response.json()["text"]
    assert "skip OCR entirely" in download_response.text


def test_lmstudio_failure_uses_fallback(app_factory, tmp_path: Path) -> None:
    lm_client = StubOCRClient(errors=[RuntimeError("lm down")])
    tesseract_client = StubOCRClient(responses=["fallback text"])
    app = app_factory(lm_client=lm_client, tesseract_client=tesseract_client)
    pdf_path = tmp_path / "image-only.pdf"
    make_pdf(pdf_path, [""])

    with TestClient(app) as client:
        with pdf_path.open("rb") as handle:
            create_response = client.post("/api/jobs", files={"file": ("image-only.pdf", handle, "application/pdf")})
        job_id = create_response.json()["id"]
        assert wait_for_terminal_status(client, job_id) == "completed"
        result_response = client.get(f"/api/jobs/{job_id}/result")

    page = result_response.json()["pages"][0]
    assert page["method"] == "fallback_ocr"
    assert page["text"] == "fallback text"
    assert lm_client.calls == 1
    assert tesseract_client.calls == 1


def test_partial_failure_keeps_successful_pages(app_factory, tmp_path: Path) -> None:
    lm_client = StubOCRClient(responses=["", "lm extracted"])
    tesseract_client = StubOCRClient(responses=[""])
    app = app_factory(lm_client=lm_client, tesseract_client=tesseract_client)
    pdf_path = tmp_path / "mixed.pdf"
    make_pdf(pdf_path, ["", ""])

    with TestClient(app) as client:
        with pdf_path.open("rb") as handle:
            create_response = client.post("/api/jobs", files={"file": ("mixed.pdf", handle, "application/pdf")})
        job_id = create_response.json()["id"]
        assert wait_for_terminal_status(client, job_id) == "partial_failed"
        job_response = client.get(f"/api/jobs/{job_id}")
        result_response = client.get(f"/api/jobs/{job_id}/result")

    assert job_response.json()["summary"]["failed_pages"] == 1
    assert [page["page_number"] for page in result_response.json()["pages"]] == [1, 2]
    assert result_response.json()["pages"][1]["text"] == "lm extracted"

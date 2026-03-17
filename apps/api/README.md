# GoatOCR API

FastAPI backend for GoatOCR. It accepts PDF uploads, stores job metadata in SQLite, runs page-by-page OCR in a background worker, calls LM Studio for `glm-ocr`, and falls back to Tesseract when the model call fails or returns empty text.

## Requirements

- Python 3.9+
- `tesseract` on `PATH` for fallback OCR at runtime

## Install

```bash
cd apps/api
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
```

## Run

```bash
cd apps/api
source .venv/bin/activate
python3 -m uvicorn app.main:app --reload
```

## Environment

- `GOATOCR_LMSTUDIO_URL` default: `http://127.0.0.1:1234`
- `GOATOCR_LMSTUDIO_MODEL` default: `glm-ocr`
- `GOATOCR_CORS_ORIGIN` default: `http://localhost:3000`
- `GOATOCR_MAX_UPLOAD_SIZE_BYTES` default: `26214400`
- `GOATOCR_MAX_PAGE_COUNT` default: `100`

## Test

```bash
cd apps/api
source .venv/bin/activate
python3 -m pytest
```

# GoatOCR

GoatOCR is a local-first OCR web app for PDFs. It uses a Next.js frontend, a FastAPI backend, LM Studio for `glm-ocr`, and Tesseract as a fallback OCR engine.

## Apps

- `apps/web`: web interface
- `apps/api`: OCR API, job worker, and persistence layer

## Development

See:

- `apps/web/README.md`
- `apps/api/README.md`

Start the full dev stack:

```bash
npm run dev
```

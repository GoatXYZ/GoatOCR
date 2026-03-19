# 🐐 GoatOCR

**A local-first OCR web app for PDFs.**

Upload a PDF, extract text from every page — using embedded text, AI-powered OCR, or Tesseract as a fallback. Everything runs on your machine. No cloud. No data leaves your network. 🔒

---

## ✨ Features

### 📤 Upload & Process

- 🗂️ Drag-and-drop or click-to-upload PDF files
- 📏 Configurable file size (default 25 MB) and page count (default 100) limits
- ⚡ Background job queue with real-time progress tracking
- 📊 Per-page status — see exactly which pages succeeded, failed, or used fallback

### 🧠 Smart OCR Pipeline

Each page goes through a three-stage extraction chain:

1. 📝 **Embedded text** — Extract native text directly from the PDF (fastest)
2. 🤖 **AI OCR** — Render to 300 DPI image → process with LM Studio (`glm-ocr`)
3. 🔡 **Tesseract fallback** — System OCR engine as a last resort

### 📄 Results & Export

- 👁️ Per-page results with extraction method and quality flags
- 💾 Download full extracted text as `.txt`
- 📋 View results in-browser with page-by-page breakdown

### 🖥️ UI

- 🌗 Dark / light theme toggle with session persistence
- 🔄 Live progress polling during processing (every 3s)
- 📜 Job history — browse your last 20 OCR jobs

---

## 🏗️ Architecture

```
apps/
├── web/                          # Next.js frontend
│   ├── app/
│   │   ├── page.tsx              # Root → redirects to /upload
│   │   ├── upload/               # PDF upload interface
│   │   ├── jobs/                 # Job listing & status tracking
│   │   └── results/              # OCR results viewer
│   ├── components/               # Reusable React components
│   └── lib/                      # API clients & utilities
├── api/                          # FastAPI backend
│   └── app/
│       ├── main.py               # API endpoints
│       ├── config.py             # Environment configuration
│       ├── database.py           # SQLite persistence
│       ├── ocr.py                # OCR client implementations
│       ├── processing.py         # Page/job processing logic
│       ├── queue_worker.py       # Background job queue
│       └── storage.py            # File storage management
└── data/                         # Runtime data (uploads, artifacts, DB)
```

---

## 🔌 API Endpoints

| Method | Endpoint                        | Description                    |
| ------ | ------------------------------- | ------------------------------ |
| `POST` | `/api/jobs`                     | Upload PDF, start OCR job      |
| `GET`  | `/api/jobs`                     | List recent jobs (paginated)   |
| `GET`  | `/api/jobs/{id}`                | Get job status and progress    |
| `GET`  | `/api/jobs/{id}/result`         | Get per-page OCR results       |
| `GET`  | `/api/jobs/{id}/download.txt`   | Download extracted text        |
| `GET`  | `/health`                       | Health check                   |

---

## 🚀 Getting Started

### Prerequisites

- **Node.js** 18+
- **Python** 3.9+
- [**LM Studio**](https://lmstudio.ai/) with `glm-ocr` model loaded (optional, for AI OCR)
- [**Tesseract**](https://github.com/tesseract-ocr/tesseract) installed (optional, for fallback OCR)

### Install & Dev

```bash
npm install
npm run dev
```

This starts both services concurrently:
- 🌐 **Frontend** → `http://localhost:3000`
- ⚙️ **Backend** → `http://127.0.0.1:8000`

### Test

```bash
npm run test          # Run all tests
npm run test:web      # Frontend only (Vitest)
npm run test:api      # Backend only (pytest)
```

---

## ⚙️ Configuration

| Variable | Default | Description |
| -------- | ------- | ----------- |
| `GOATOCR_LMSTUDIO_URL` | `http://127.0.0.1:1234` | LM Studio API endpoint |
| `GOATOCR_LMSTUDIO_MODEL` | `glm-ocr` | OCR model name |
| `GOATOCR_LMSTUDIO_TIMEOUT` | `45` | Request timeout (seconds) |
| `GOATOCR_EMBEDDED_TEXT_THRESHOLD` | `20` | Min chars to skip OCR |
| `GOATOCR_MAX_UPLOAD_SIZE_BYTES` | `26214400` | Max file size (25 MB) |
| `GOATOCR_MAX_PAGE_COUNT` | `100` | Max pages per PDF |
| `GOATOCR_DATA_DIR` | `./data` | Data directory path |

---

## 📦 Tech Stack

| Layer            | Technology              |
| ---------------- | ----------------------- |
| ⚛️ Frontend      | Next.js 15 + React 19   |
| 🔷 Language      | TypeScript + Python      |
| ⚙️ Backend       | FastAPI + Uvicorn        |
| 🗄️ Database      | SQLite                   |
| 📄 PDF Parsing   | PyMuPDF                  |
| 🤖 AI OCR        | LM Studio (glm-ocr)     |
| 🔡 Fallback OCR  | Tesseract (pytesseract)  |
| 🧪 Test          | Vitest + pytest          |

---

## 📄 License

MIT

---

<p align="center">
  🐐 Built by <a href="https://github.com/GoatXYZ">GOAT.XYZ</a>
</p>

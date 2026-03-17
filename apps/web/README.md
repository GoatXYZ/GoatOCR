# GoatOCR Web App

Next.js App Router frontend for GoatOCR. This app is an operator shell with:

- Upload screen (`/upload`)
- Recent jobs list (`/jobs`)
- Job status/progress (`/jobs/[id]`)
- Results view (`/results/[id]`)

## Setup

From repo root:

```bash
npm install
```

Set API URL overrides only if you want to bypass the built-in proxy:

```bash
cp apps/web/.env.example apps/web/.env.local
```

## Run

From repo root:

```bash
npm run dev
```

This starts both:

- Next.js at `http://localhost:3000`
- FastAPI at `http://127.0.0.1:8000`

Open `http://localhost:3000`. By default the frontend uses same-origin `/api/...` requests and Next.js proxies them to the local FastAPI server.

## Test

From repo root:

```bash
npm run test:web
```

## Environment

- `NEXT_PUBLIC_API_BASE_URL`: Optional browser-visible API base URL override.
- `GOATOCR_INTERNAL_API_ORIGIN`: Internal proxy target for Next.js rewrites. Default: `http://127.0.0.1:8000`

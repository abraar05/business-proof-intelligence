# Business Proof Intelligence (BPI)

Local-first application for turning business evidence (invoices, receipts, chat
screenshots, bank slips, IMEI photos) into structured, verified, reconciled and
auditable records. Every record is traceable to a permanent Proof ID.

**Live demo:** _deploying — see below_

## Quick start (Windows 11, no admin)

1. Extract the release ZIP.
2. Run `scripts\install_bpi.ps1` once (creates `.venv`, installs dependencies).
3. Run `scripts\start_bpi.bat` (starts server on http://127.0.0.1:8730 and opens browser).

## Run from source

```
# backend
set PYTHONPATH=backend
python -m uvicorn app.main:app --port 8730

# frontend (dev, proxies /api to :8730)
cd frontend && npm install && npm run dev
```

## Tests

```
set PYTHONPATH=backend
python -m pytest -q
```

37 tests (18 acceptance + 19 unit). Real OCR tests use the bundled engines.

## Cloud deployment (free)

The repository ships a `Dockerfile` and a `render.yaml` blueprint: one free
Render web service runs FastAPI, the built React frontend and Tesseract OCR
(eng / ben / chi_sim) behind a single public URL, and redeploys on every push.

1. Fork/push this repo to GitHub.
2. In Render: **New → Blueprint → select the repo** (uses `render.yaml`).
3. Optional — protect the demo with HTTP Basic auth by adding the secrets
   `BPI_AUTH_USER` and `BPI_AUTH_PASS` in the service's environment settings;
   the browser prompts for them natively.

Notes: the cloud instance uses an ephemeral disk, so imported demo data resets
on each redeploy; the OCR worker starts on demand from the Processing Centre.

## Features

- 27 normalised SQLite tables, foreign keys, indexes
- Proof IDs `PRF-000001` ... with many-to-many evidence links
- CPU OCR: English/Chinese/Bengali (Tesseract 5.4 bundled on Windows;
  PaddleOCR optional on Windows, Tesseract in the cloud image)
- ZIP ingestion with traversal/bomb protection, SHA-256 + perceptual duplicates
- Structured extraction, conservative record creation, verification workbench
- Reconciliation proposals (never auto-approved)
- 17 required Excel sheets (+ Product Catalogue + Audit Trail = 19 tabs)
- Backups, audit logs, global search, dashboard

## Limitations

- OCR accuracy depends on image quality and language; low-confidence results are
  flagged for human verification rather than auto-corrected.
- Cloud AI is disabled by default and requires explicit consent.

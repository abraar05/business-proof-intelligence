# Business Proof Intelligence (BPI)

Local-first application for turning business evidence (invoices, receipts, chat
screenshots, bank slips, IMEI photos) into structured, verified, reconciled and
auditable records. Every record is traceable to a permanent Proof ID.

**Live demo:** https://abthehitler05--bpi-web.modal.run
**Source:** https://github.com/abraar05/business-proof-intelligence

> Hosted on Modal (free tier). Demo data is ephemeral and resets when the
> container is replaced; use Exports or Backups to keep anything important.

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

## Cloud deployment (free, no card)

The demo runs on **Modal** ($30/month free compute, custom Debian image, no
credit card). It runs FastAPI, the built React frontend and Tesseract OCR
(eng / ben / chi_sim) behind one public HTTPS URL. To redeploy from scratch:

```powershell
python -m pip install --upgrade modal
modal setup
modal deploy deploy/modal_app.py
```

Optional Basic auth: set `BPI_AUTH_USER` and `BPI_AUTH_PASS` before deploying.
See [`docs/MODAL-DEPLOY.md`](docs/MODAL-DEPLOY.md) for cost, data and operations.

A Render Blueprint (`render.yaml`) and a plain `Dockerfile` are also included
for hosts that support Docker; the earlier Render free instance is currently
unreachable, which is why Modal is the recommended path.

Notes: Modal containers use ephemeral disk, so imported demo data resets on
redeploy; the OCR worker runs inside the app container.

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

# ---------------------------------------------------------------------------
# Business Proof Intelligence — cloud image (FastAPI + built React frontend
# + Tesseract OCR).  Used by Render's free Docker web service.
# ---------------------------------------------------------------------------

# --- stage 1: build the React frontend -------------------------------------
FROM node:20-alpine AS frontend
WORKDIR /build
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# --- stage 2: runtime -------------------------------------------------------
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    BPI_OCR_ENGINE=tesseract \
    BPI_AUTO_START_WORKER=0

WORKDIR /app

# Tesseract with English, Bengali and Simplified Chinese language data.
RUN apt-get update && apt-get install -y --no-install-recommends \
        tesseract-ocr \
        tesseract-ocr-eng \
        tesseract-ocr-ben \
        tesseract-ocr-chi-sim \
        curl \
        libglib2.0-0 \
        libgl1 \
    && (apt-get install -y --no-install-recommends tesseract-ocr-osd || true) \
    && rm -rf /var/lib/apt/lists/* \
    && tesseract --version \
    && tesseract --list-langs

COPY requirements.cloud.txt ./
RUN pip install -r requirements.cloud.txt

COPY backend/ ./backend/
COPY --from=frontend /build/dist ./frontend/dist

WORKDIR /app/backend
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=6s --start-period=30s --retries=3 \
    CMD curl -fsS "http://127.0.0.1:${PORT:-8000}/api/health" || exit 1

# Render injects $PORT; fall back to 8000 for local `docker run`.
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers"]

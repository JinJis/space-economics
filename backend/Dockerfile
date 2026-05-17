# syntax=docker/dockerfile:1.7
#
# Multi-stage image for the Space DC Simulator backend.
#
#   target=dev   python + deps only; source is bind-mounted at runtime
#                and uvicorn runs with --reload
#   target=prod  python + deps + backend source + frontend/dist baked in,
#                so a single container serves /api/* and /
#
# Build context is the repo root (so the frontend-builder stage can see
# frontend/).

# ---- Stage 1: build the SPA -------------------------------------------------
FROM node:20-alpine AS frontend-builder
WORKDIR /app
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# ---- Stage 2: python base with deps ----------------------------------------
FROM python:3.11-slim AS python-base
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /app
COPY backend/requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt
EXPOSE 8000

# ---- Stage 3a: dev (source mounted at runtime) ------------------------------
FROM python-base AS dev
CMD ["python3", "-m", "uvicorn", "backend.app:app", \
     "--host", "0.0.0.0", "--port", "8000", "--reload"]

# ---- Stage 3b: prod (source + built SPA baked in) ---------------------------
FROM python-base AS prod
COPY backend /app/backend
COPY --from=frontend-builder /app/dist /app/frontend/dist
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health').read()" \
    || exit 1
CMD ["python3", "-m", "uvicorn", "backend.app:app", \
     "--host", "0.0.0.0", "--port", "8000"]

# Image commune API + worker (contexte de build : racine du dépôt).
FROM python:3.12-slim AS base
COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /uvx /bin/
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1
WORKDIR /app
COPY pyproject.toml uv.lock ./
COPY apps/api apps/api
COPY apps/worker apps/worker
COPY packages packages
RUN uv sync --frozen --no-dev
RUN useradd --create-home --uid 10001 app
USER app

FROM base AS api
EXPOSE 8000
CMD ["uvicorn", "findme_api.main:app", "--host", "0.0.0.0", "--port", "8000"]

FROM base AS worker
CMD ["arq", "findme_worker.main.WorkerSettings"]

FROM python:3.15-slim-bookworm AS builder

COPY --from=ghcr.io/astral-sh/uv:0.13.6 /uv /uvx /bin/

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

FROM builder AS prod

COPY src/ai_scheduler ./src/ai_scheduler

RUN useradd --create-home --uid 10001 appuser \
    && mkdir -p /app/tmp \
    && chown -R appuser:appuser /app

USER appuser

CMD ["/app/.venv/bin/python", "-m", "src.ai_scheduler.app"]

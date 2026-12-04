FROM python:3.13-slim

LABEL org.opencontainers.image.title="marathon-etl-project" \
      org.opencontainers.image.description="ETL pipeline for marathon results, 2000-2019" \
      org.opencontainers.image.source="https://github.com/ericmooreuva/marathons-etl-project"

COPY --from=ghcr.io/astral-sh/uv:0.12.18 /uv /bin/uv
RUN useradd --create-home app
WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project --no-cache

COPY src/ ./src/
COPY tests/ ./tests/
COPY data/ ./data/

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONPATH=/app/src
USER app

ENTRYPOINT ["python", "-m", "pipeline"]
CMD ["--data-dir", "data", "--output-dir", "output"]

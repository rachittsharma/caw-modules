# ---- Stage 1: Builder ----
FROM python:3.12-slim AS builder

WORKDIR /app

# Install dependencies into virtual environment
COPY api/requirements.txt ./requirements.txt
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY api/app ./app

# ---- Stage 2: Runtime ----
FROM python:3.12-slim

WORKDIR /app

# Copy virtual environment and app from builder
COPY --from=builder /opt/venv /opt/venv
COPY --from=builder /app/app ./app

ENV PATH="/opt/venv/bin:$PATH"
ENV PORT=8000
ENV HOST=0.0.0.0

# Non-root security hardening (defense-in-depth)
RUN groupadd -r appgroup && useradd -r -g appgroup -s /bin/false appuser
USER appuser

EXPOSE 8000

# Container healthcheck
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD curl.exe -f http://localhost:8000/live || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

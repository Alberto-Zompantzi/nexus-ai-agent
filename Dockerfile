# FinShield AI — Multi-stage production image
FROM python:3.11-slim AS builder

WORKDIR /build

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

COPY requirements.txt .
RUN pip install --upgrade pip && pip wheel --wheel-dir /wheels -r requirements.txt


FROM python:3.11-slim AS runtime

WORKDIR /app

ARG UID=1000
ARG GID=1000

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    STREAMLIT_SERVER_PORT=8501 \
    STREAMLIT_SERVER_ADDRESS=0.0.0.0 \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

# Non-root user. Match UID/GID with the host user that owns the bind mounts
# so Chroma SQLite / logs are readable and writable from both sides.
# Build with e.g. `docker build --build-arg UID=1001 --build-arg GID=1001`
# when the host user differs from the 1000 default.
RUN set -eux; \
    groupadd --system --gid "${GID}" appgroup; \
    useradd  --system --uid "${UID}" --gid appgroup --create-home --shell /bin/bash appuser; \
    apt-get update; \
    apt-get install -y --no-install-recommends curl; \
    rm -rf /var/lib/apt/lists/*

COPY --from=builder /wheels /wheels
COPY requirements.txt .
RUN pip install --no-cache-dir /wheels/* && rm -rf /wheels

COPY . .

RUN set -eux; \
    mkdir -p /app/data/raw /app/data/vectorized /app/logs; \
    chown -R "${UID}:${GID}" /app /home/appuser; \
    chmod -R u+rwX,g+rwX /app/data /app/logs

EXPOSE 8501

USER ${UID}:${GID}

HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

CMD ["streamlit", "run", "src/ui/app.py", \
     "--server.port=8501", \
     "--server.address=0.0.0.0", \
     "--server.headless=true"]

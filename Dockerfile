# ╔══════════════════════════════════════════════════════════════╗
# ║  Reference Dockerfile — Docker Lab                         ║
# ║                                                            ║
# ║  This is a model Dockerfile with ALL best practices.       ║
# ║  Use it as a starting point for your projects.             ║
# ║                                                            ║
# ║  For functional examples, see:                             ║
# ║  • labs/lab-02-python-api/Dockerfile                       ║
# ║  • labs/lab-03-compose-fullstack/api/Dockerfile            ║
# ╚══════════════════════════════════════════════════════════════╝

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STAGE 1: Build (full image with build tools)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FROM python:3.12-slim AS builder

# Build arguments (do not persist in the final container)
ARG APP_VERSION=1.0.0

WORKDIR /app

# 1️⃣ Dependencies FIRST (cache-friendly)
COPY requirements.txt .
RUN pip install \
    --no-cache-dir \
    --target=/app/deps \
    -r requirements.txt

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STAGE 2: Runtime (minimal image, only what's needed)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FROM python:3.12-slim AS runtime

# Metadata
LABEL maintainer="your-email@example.com"
LABEL version="${APP_VERSION}"

# Environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_PORT=8000

WORKDIR /app

# 2️⃣ Copy ONLY the dependencies from the build stage
COPY --from=builder /app/deps /usr/local/lib/python3.12/site-packages/

# 3️⃣ Application code LAST (changes most often)
COPY . .

# 4️⃣ Port (documentation — -p in docker run actually opens it)
EXPOSE ${APP_PORT}

# 5️⃣ Health check
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:${APP_PORT}/health')" || exit 1

# 6️⃣ Non-root user (security)
RUN adduser --disabled-password --gecos "" appuser
USER appuser

# 7️⃣ Startup command (exec form — handles signals)
CMD ["python", "app.py"]

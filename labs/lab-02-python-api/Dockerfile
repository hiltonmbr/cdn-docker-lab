# ╔══════════════════════════════════════════════════════════╗
# ║  Dockerfile — Python API (Lab 02)                      ║
# ║                                                        ║
# ║  This Dockerfile demonstrates best practices:          ║
# ║  • Slim base image (minimal)                           ║
# ║  • Cache-friendly (dependencies before code)           ║
# ║  • Non-root user for security                          ║
# ║  • Integrated healthcheck                              ║
# ║  • Configurable environment variables                  ║
# ╚══════════════════════════════════════════════════════════╝

# ── 1. Base Image ──
# python:3.12-slim is based on Debian, but without extra packages
# Size: ~155 MB (vs ~900 MB for the full image)
FROM python:3.12-slim

# ── 2. Metadata ──
LABEL maintainer="docker-lab@example.com"
LABEL description="Example API for Docker Lab"
LABEL version="1.0"

# ── 3. Environment Variables ──
# PYTHONDONTWRITEBYTECODE: Don't generate .pyc (reduces clutter in container)
# PYTHONUNBUFFERED: Logs appear immediately (no buffering)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_NAME="Docker Lab API" \
    APP_VERSION="1.0.0" \
    APP_PORT=8000

# ── 4. Working Directory ──
WORKDIR /app

# ── 5. Dependencies (cache-friendly!) ──
# We copy ONLY requirements.txt first.
# If it hasn't changed between builds, this layer comes from cache
# and pip install doesn't run again. Fast build! ⚡
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── 6. Application Code ──
# Copied AFTER dependencies (changes more frequently)
COPY app.py .

# ── 7. Port ──
# EXPOSE is documentation — the port is opened by -p in docker run
EXPOSE ${APP_PORT}

# ── 8. Healthcheck ──
# Docker will check every 30s if the API is responding
# If it fails 3 consecutive times, the container is marked as "unhealthy"
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:${APP_PORT}/health')" || exit 1

# ── 9. Non-Root User ──
# Security best practice: never run as root in production
RUN adduser --disabled-password --gecos "" appuser
USER appuser

# ── 10. Startup Command ──
# CMD uses the "exec" form (JSON array) to handle signals correctly
CMD ["python", "app.py"]

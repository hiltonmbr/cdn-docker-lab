# ╔══════════════════════════════════════════════════════════╗
# ║  Dockerfile — API Fullstack (Lab 03)                   ║
# ╚══════════════════════════════════════════════════════════╝

FROM python:3.12-slim

LABEL maintainer="docker-lab@exemplo.com"
LABEL description="API Fullstack conectada ao PostgreSQL"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_PORT=8000

WORKDIR /app

# Dependências primeiro (cache-friendly)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Código da aplicação
COPY app.py .

EXPOSE ${APP_PORT}

HEALTHCHECK --interval=15s --timeout=5s --retries=5 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:${APP_PORT}/health')" || exit 1

RUN adduser --disabled-password --gecos "" appuser
USER appuser

CMD ["python", "app.py"]

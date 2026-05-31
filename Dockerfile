# ╔══════════════════════════════════════════════════════════════╗
# ║  Dockerfile de Referência — Docker Lab                     ║
# ║                                                            ║
# ║  Este é um Dockerfile modelo com TODAS as boas práticas.   ║
# ║  Use-o como ponto de partida para seus projetos.           ║
# ║                                                            ║
# ║  Para exemplos funcionais, veja:                           ║
# ║  • labs/lab-02-api-python/Dockerfile                       ║
# ║  • labs/lab-03-compose-fullstack/api/Dockerfile            ║
# ╚══════════════════════════════════════════════════════════════╝

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STAGE 1: Build (imagem completa com ferramentas de compilação)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FROM python:3.12-slim AS builder

# Argumentos de build (não persistem no contêiner final)
ARG APP_VERSION=1.0.0

WORKDIR /app

# 1️⃣ Dependências PRIMEIRO (cache-friendly)
COPY requirements.txt .
RUN pip install \
    --no-cache-dir \
    --target=/app/deps \
    -r requirements.txt

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STAGE 2: Runtime (imagem mínima, só o necessário)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FROM python:3.12-slim AS runtime

# Metadados
LABEL maintainer="seu-email@exemplo.com"
LABEL version="${APP_VERSION}"

# Variáveis de ambiente
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_PORT=8000

WORKDIR /app

# 2️⃣ Copiar APENAS as dependências do stage de build
COPY --from=builder /app/deps /usr/local/lib/python3.12/site-packages/

# 3️⃣ Código da aplicação POR ÚLTIMO (muda mais)
COPY . .

# 4️⃣ Porta (documentação — quem abre é o -p do docker run)
EXPOSE ${APP_PORT}

# 5️⃣ Health check
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:${APP_PORT}/health')" || exit 1

# 6️⃣ Usuário não-root (segurança)
RUN adduser --disabled-password --gecos "" appuser
USER appuser

# 7️⃣ Comando de inicialização (forma exec — trata sinais)
CMD ["python", "app.py"]

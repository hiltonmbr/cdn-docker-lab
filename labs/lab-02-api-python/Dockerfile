# ╔══════════════════════════════════════════════════════════╗
# ║  Dockerfile — API Python (Lab 02)                      ║
# ║                                                        ║
# ║  Este Dockerfile demonstra boas práticas:              ║
# ║  • Imagem base slim (mínima)                           ║
# ║  • Cache-friendly (dependências antes do código)       ║
# ║  • Usuário não-root para segurança                     ║
# ║  • Healthcheck integrado                               ║
# ║  • Variáveis de ambiente configuráveis                 ║
# ╚══════════════════════════════════════════════════════════╝

# ── 1. Imagem Base ──
# python:3.12-slim é baseada em Debian, mas sem pacotes extras
# Tamanho: ~155 MB (vs ~900 MB da imagem completa)
FROM python:3.12-slim

# ── 2. Metadados ──
LABEL maintainer="docker-lab@exemplo.com"
LABEL description="API de exemplo para o Docker Lab"
LABEL version="1.0"

# ── 3. Variáveis de Ambiente ──
# PYTHONDONTWRITEBYTECODE: Não gera .pyc (reduz lixo no contêiner)
# PYTHONUNBUFFERED: Logs aparecem imediatamente (sem buffer)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_NAME="Docker Lab API" \
    APP_VERSION="1.0.0" \
    APP_PORT=8000

# ── 4. Diretório de Trabalho ──
WORKDIR /app

# ── 5. Dependências (cache-friendly!) ──
# Copiamos SOMENTE o requirements.txt primeiro.
# Se ele não mudar entre builds, esta camada vem do cache
# e o pip install não roda novamente. Build rápido! ⚡
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── 6. Código da Aplicação ──
# Copiado DEPOIS das dependências (muda com mais frequência)
COPY app.py .

# ── 7. Porta ──
# EXPOSE é documentação — quem abre a porta é o -p do docker run
EXPOSE ${APP_PORT}

# ── 8. Healthcheck ──
# O Docker verificará a cada 30s se a API está respondendo
# Se falhar 3 vezes seguidas, o contêiner é marcado como "unhealthy"
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:${APP_PORT}/health')" || exit 1

# ── 9. Usuário Não-Root ──
# Boa prática de segurança: nunca rode como root em produção
RUN adduser --disabled-password --gecos "" appuser
USER appuser

# ── 10. Comando de Inicialização ──
# CMD usa a forma "exec" (array JSON) para tratar sinais corretamente
CMD ["python", "app.py"]

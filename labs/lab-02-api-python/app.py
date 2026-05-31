"""
🐳 Docker Lab — API Python de Exemplo
======================================

API simples construída com FastAPI para demonstrar:
- Criação de imagem Docker customizada (Dockerfile)
- Endpoints REST (GET, POST)
- Variáveis de ambiente
- Health check
"""

import os
from datetime import datetime, timezone
from http import HTTPStatus

# ── FastAPI é instalada via requirements.txt ──
from fastapi import FastAPI
from fastapi.responses import JSONResponse

# ═══════════════════════════════════════════════════════
# Configuração via variáveis de ambiente
# ═══════════════════════════════════════════════════════
APP_NAME = os.getenv("APP_NAME", "Docker Lab API")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
APP_PORT = int(os.getenv("APP_PORT", "8000"))

# ═══════════════════════════════════════════════════════
# Inicialização da aplicação
# ═══════════════════════════════════════════════════════
app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="API de exemplo para o laboratório de Docker",
)

# Contador simples em memória (para demonstração)
request_counter = {"total": 0}


# ═══════════════════════════════════════════════════════
# Endpoints
# ═══════════════════════════════════════════════════════


@app.get("/", summary="Página inicial")
def root():
    """Retorna informações básicas da API."""
    request_counter["total"] += 1
    return {
        "mensagem": f"🐳 Bem-vindo ao {APP_NAME}!",
        "versao": APP_VERSION,
        "documentacao": "/docs",
        "endpoints": ["/", "/health", "/info", "/echo"],
        "total_requisicoes": request_counter["total"],
    }


@app.get("/health", summary="Health check")
def health():
    """
    Endpoint de verificação de saúde.
    Usado pelo Docker HEALTHCHECK para monitorar o contêiner.
    """
    return JSONResponse(
        status_code=HTTPStatus.OK,
        content={
            "status": "healthy",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )


@app.get("/info", summary="Informações do ambiente")
def info():
    """
    Retorna informações sobre o ambiente de execução.
    Útil para verificar variáveis de ambiente e hostname
    (que dentro do Docker é o ID do contêiner).
    """
    request_counter["total"] += 1
    return {
        "app_name": APP_NAME,
        "app_version": APP_VERSION,
        "hostname": os.uname().nodename,  # ID do contêiner no Docker
        "python_version": os.popen("python --version").read().strip(),
        "environment": {
            "APP_PORT": APP_PORT,
            "APP_NAME": APP_NAME,
        },
    }


@app.post("/echo", summary="Eco — repete o que você enviar")
def echo(payload: dict):
    """
    Recebe um JSON e devolve o mesmo conteúdo.
    Útil para testar POST requests e verificar conectividade.
    """
    request_counter["total"] += 1
    return {
        "recebido": payload,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "mensagem": "Dados recebidos com sucesso! ✅",
    }


# ═══════════════════════════════════════════════════════
# Execução direta (python app.py)
# ═══════════════════════════════════════════════════════
if __name__ == "__main__":
    import uvicorn

    print(f"🚀 Iniciando {APP_NAME} v{APP_VERSION} na porta {APP_PORT}")
    uvicorn.run(app, host="0.0.0.0", port=APP_PORT)

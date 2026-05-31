"""
🐳 Docker Lab — API Fullstack (Lab 03)
=======================================

API FastAPI conectada ao PostgreSQL via Docker Compose.
Demonstra comunicação entre contêineres via DNS interno.
"""

import os
import time
from datetime import datetime, timezone
from http import HTTPStatus

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

# ── Tentativa de conexão com PostgreSQL ──
# psycopg2 é o driver PostgreSQL mais usado em Python
import psycopg2
from psycopg2.extras import RealDictCursor

# ═══════════════════════════════════════════════════════
# Configuração via variáveis de ambiente
# ═══════════════════════════════════════════════════════
DB_HOST = os.getenv("DB_HOST", "postgres")          # Nome do serviço no Compose!
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "dockerlab")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "segredo")
APP_PORT = int(os.getenv("APP_PORT", "8000"))

# ═══════════════════════════════════════════════════════
# Aplicação
# ═══════════════════════════════════════════════════════
app = FastAPI(
    title="Docker Lab — API Fullstack",
    version="1.0.0",
    description="API conectada ao PostgreSQL via Docker Compose",
)


def get_db_connection():
    """Cria uma conexão com o PostgreSQL."""
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        cursor_factory=RealDictCursor,
    )


def wait_for_db(max_retries: int = 10, delay: int = 2):
    """Aguarda o PostgreSQL estar pronto (retry com backoff)."""
    for attempt in range(1, max_retries + 1):
        try:
            conn = get_db_connection()
            conn.close()
            print(f"✅ PostgreSQL conectado na tentativa {attempt}")
            return True
        except psycopg2.OperationalError:
            print(f"⏳ Aguardando PostgreSQL... tentativa {attempt}/{max_retries}")
            time.sleep(delay)
    raise RuntimeError("❌ Não foi possível conectar ao PostgreSQL")


def init_db():
    """Cria a tabela de tarefas se não existir."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tarefas (
            id SERIAL PRIMARY KEY,
            titulo VARCHAR(200) NOT NULL,
            concluida BOOLEAN DEFAULT FALSE,
            criada_em TIMESTAMP DEFAULT NOW()
        );
    """)
    # Inserir dados de exemplo se a tabela estiver vazia
    cur.execute("SELECT COUNT(*) as total FROM tarefas;")
    if cur.fetchone()["total"] == 0:
        cur.execute("""
            INSERT INTO tarefas (titulo) VALUES
                ('Estudar Docker'),
                ('Criar um Dockerfile'),
                ('Montar um docker-compose.yml');
        """)
    conn.commit()
    cur.close()
    conn.close()
    print("✅ Banco de dados inicializado")


# ═══════════════════════════════════════════════════════
# Startup
# ═══════════════════════════════════════════════════════
@app.on_event("startup")
def startup():
    """Aguarda o banco e inicializa a tabela."""
    wait_for_db()
    init_db()


# ═══════════════════════════════════════════════════════
# Endpoints
# ═══════════════════════════════════════════════════════
@app.get("/", summary="Página inicial")
def root():
    return {
        "mensagem": "🐳 API Fullstack — Docker Compose Lab",
        "endpoints": {
            "listar_tarefas": "GET /tarefas",
            "criar_tarefa": "POST /tarefas",
            "concluir_tarefa": "PATCH /tarefas/{id}/concluir",
            "health": "GET /health",
            "docs": "GET /docs",
        },
    }


@app.get("/health", summary="Health check")
def health():
    """Verifica se a API e o banco estão saudáveis."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT 1;")
        cur.close()
        conn.close()
        return JSONResponse(
            status_code=HTTPStatus.OK,
            content={
                "status": "healthy",
                "database": "connected",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=HTTPStatus.SERVICE_UNAVAILABLE,
            content={"status": "unhealthy", "error": str(e)},
        )


@app.get("/tarefas", summary="Listar todas as tarefas")
def listar_tarefas():
    """Retorna todas as tarefas do banco de dados."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM tarefas ORDER BY id;")
    tarefas = cur.fetchall()
    cur.close()
    conn.close()
    return {
        "total": len(tarefas),
        "tarefas": [
            {
                "id": t["id"],
                "titulo": t["titulo"],
                "concluida": t["concluida"],
                "criada_em": t["criada_em"].isoformat() if t["criada_em"] else None,
            }
            for t in tarefas
        ],
    }


@app.post("/tarefas", status_code=HTTPStatus.CREATED, summary="Criar nova tarefa")
def criar_tarefa(payload: dict):
    """
    Cria uma nova tarefa.

    Envie: `{"titulo": "Minha nova tarefa"}`
    """
    titulo = payload.get("titulo")
    if not titulo:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail="Campo 'titulo' é obrigatório",
        )

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO tarefas (titulo) VALUES (%s) RETURNING id, titulo, concluida, criada_em;",
        (titulo,),
    )
    tarefa = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()

    return {
        "mensagem": "Tarefa criada com sucesso! ✅",
        "tarefa": {
            "id": tarefa["id"],
            "titulo": tarefa["titulo"],
            "concluida": tarefa["concluida"],
            "criada_em": tarefa["criada_em"].isoformat() if tarefa["criada_em"] else None,
        },
    }


@app.patch("/tarefas/{tarefa_id}/concluir", summary="Marcar tarefa como concluída")
def concluir_tarefa(tarefa_id: int):
    """Marca uma tarefa como concluída."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE tarefas SET concluida = TRUE WHERE id = %s RETURNING id, titulo, concluida;",
        (tarefa_id,),
    )
    tarefa = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()

    if not tarefa:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail=f"Tarefa {tarefa_id} não encontrada",
        )

    return {
        "mensagem": f"Tarefa '{tarefa['titulo']}' concluída! 🎉",
        "tarefa": dict(tarefa),
    }


# ═══════════════════════════════════════════════════════
# Execução
# ═══════════════════════════════════════════════════════
if __name__ == "__main__":
    import uvicorn

    print(f"🚀 Iniciando API na porta {APP_PORT}")
    print(f"📦 Banco: {DB_HOST}:{DB_PORT}/{DB_NAME}")
    uvicorn.run(app, host="0.0.0.0", port=APP_PORT)

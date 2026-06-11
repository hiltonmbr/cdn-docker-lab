"""
🐳 Docker Lab — Fullstack API (Lab 03)
=======================================

FastAPI connected to PostgreSQL via Docker Compose.
Demonstrates container-to-container communication via internal DNS.
"""

import os
import time
from datetime import datetime, timezone
from http import HTTPStatus

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

# ── PostgreSQL connection attempt ──
# psycopg2 is the most widely used PostgreSQL driver in Python
import psycopg2
from psycopg2.extras import RealDictCursor

# ═══════════════════════════════════════════════════════
# Configuration via environment variables
# ═══════════════════════════════════════════════════════
DB_HOST = os.getenv("DB_HOST", "postgres")          # Service name in Compose!
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "dockerlab")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "secret")
APP_PORT = int(os.getenv("APP_PORT", "8000"))

# ═══════════════════════════════════════════════════════
# Application
# ═══════════════════════════════════════════════════════
app = FastAPI(
    title="Docker Lab — Fullstack API",
    version="1.0.0",
    description="API connected to PostgreSQL via Docker Compose",
)


def get_db_connection():
    """Creates a connection to PostgreSQL."""
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        cursor_factory=RealDictCursor,
    )


def wait_for_db(max_retries: int = 10, delay: int = 2):
    """Waits for PostgreSQL to be ready (retry with backoff)."""
    for attempt in range(1, max_retries + 1):
        try:
            conn = get_db_connection()
            conn.close()
            print(f"✅ PostgreSQL connected on attempt {attempt}")
            return True
        except psycopg2.OperationalError:
            print(f"⏳ Waiting for PostgreSQL... attempt {attempt}/{max_retries}")
            time.sleep(delay)
    raise RuntimeError("❌ Could not connect to PostgreSQL")


def init_db():
    """Creates the tasks table if it doesn't exist."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id SERIAL PRIMARY KEY,
            title VARCHAR(200) NOT NULL,
            completed BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT NOW()
        );
    """)
    # Insert example data if the table is empty
    cur.execute("SELECT COUNT(*) as total FROM tasks;")
    if cur.fetchone()["total"] == 0:
        cur.execute("""
            INSERT INTO tasks (title) VALUES
                ('Study Docker'),
                ('Create a Dockerfile'),
                ('Set up a docker-compose.yml');
        """)
    conn.commit()
    cur.close()
    conn.close()
    print("✅ Database initialized")


# ═══════════════════════════════════════════════════════
# Startup
# ═══════════════════════════════════════════════════════
@app.on_event("startup")
def startup():
    """Waits for the database and initializes the table."""
    wait_for_db()
    init_db()


# ═══════════════════════════════════════════════════════
# Endpoints
# ═══════════════════════════════════════════════════════
@app.get("/", summary="Home page")
def root():
    return {
        "message": "🐳 Fullstack API — Docker Compose Lab",
        "endpoints": {
            "list_tasks": "GET /tasks",
            "create_task": "POST /tasks",
            "complete_task": "PATCH /tasks/{id}/complete",
            "health": "GET /health",
            "docs": "GET /docs",
        },
    }


@app.get("/health", summary="Health check")
def health():
    """Checks if the API and database are healthy."""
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


@app.get("/tasks", summary="List all tasks")
def list_tasks():
    """Returns all tasks from the database."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM tasks ORDER BY id;")
    tasks = cur.fetchall()
    cur.close()
    conn.close()
    return {
        "total": len(tasks),
        "tasks": [
            {
                "id": t["id"],
                "title": t["title"],
                "completed": t["completed"],
                "created_at": t["created_at"].isoformat() if t["created_at"] else None,
            }
            for t in tasks
        ],
    }


@app.post("/tasks", status_code=HTTPStatus.CREATED, summary="Create new task")
def create_task(payload: dict):
    """
    Creates a new task.

    Send: `{"title": "My new task"}`
    """
    title = payload.get("title")
    if not title:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail="Field 'title' is required",
        )

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO tasks (title) VALUES (%s) RETURNING id, title, completed, created_at;",
        (title,),
    )
    task = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()

    return {
        "message": "Task created successfully! ✅",
        "task": {
            "id": task["id"],
            "title": task["title"],
            "completed": task["completed"],
            "created_at": task["created_at"].isoformat() if task["created_at"] else None,
        },
    }


@app.patch("/tasks/{task_id}/complete", summary="Mark task as completed")
def complete_task(task_id: int):
    """Marks a task as completed."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE tasks SET completed = TRUE WHERE id = %s RETURNING id, title, completed;",
        (task_id,),
    )
    task = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()

    if not task:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail=f"Task {task_id} not found",
        )

    return {
        "message": f"Task '{task['title']}' completed! 🎉",
        "task": dict(task),
    }


# ═══════════════════════════════════════════════════════
# Execution
# ═══════════════════════════════════════════════════════
if __name__ == "__main__":
    import uvicorn

    print(f"🚀 Starting API on port {APP_PORT}")
    print(f"📦 Database: {DB_HOST}:{DB_PORT}/{DB_NAME}")
    uvicorn.run(app, host="0.0.0.0", port=APP_PORT)

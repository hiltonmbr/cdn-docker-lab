"""
🐳 Docker Lab — Example Python API
====================================

Simple API built with FastAPI to demonstrate:
- Custom Docker image creation (Dockerfile)
- REST endpoints (GET, POST)
- Environment variables
- Health check
"""

import os
from datetime import datetime, timezone
from http import HTTPStatus

# ── FastAPI is installed via requirements.txt ──
from fastapi import FastAPI
from fastapi.responses import JSONResponse

# ═══════════════════════════════════════════════════════
# Configuration via environment variables
# ═══════════════════════════════════════════════════════
APP_NAME = os.getenv("APP_NAME", "Docker Lab API")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
APP_PORT = int(os.getenv("APP_PORT", "8000"))

# ═══════════════════════════════════════════════════════
# Application initialization
# ═══════════════════════════════════════════════════════
app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="Example API for Docker Lab",
)

# Simple in-memory counter (for demonstration)
request_counter = {"total": 0}


# ═══════════════════════════════════════════════════════
# Endpoints
# ═══════════════════════════════════════════════════════


@app.get("/", summary="Home page")
def root():
    """Returns basic API information."""
    request_counter["total"] += 1
    return {
        "message": f"🐳 Welcome to {APP_NAME}!",
        "version": APP_VERSION,
        "documentation": "/docs",
        "endpoints": ["/", "/health", "/info", "/echo"],
        "total_requests": request_counter["total"],
    }


@app.get("/health", summary="Health check")
def health():
    """
    Health check endpoint.
    Used by Docker HEALTHCHECK to monitor the container.
    """
    return JSONResponse(
        status_code=HTTPStatus.OK,
        content={
            "status": "healthy",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )


@app.get("/info", summary="Environment information")
def info():
    """
    Returns information about the execution environment.
    Useful for checking environment variables and hostname
    (which inside Docker is the container ID).
    """
    request_counter["total"] += 1
    return {
        "app_name": APP_NAME,
        "app_version": APP_VERSION,
        "hostname": os.uname().nodename,  # Container ID in Docker
        "python_version": os.popen("python --version").read().strip(),
        "environment": {
            "APP_PORT": APP_PORT,
            "APP_NAME": APP_NAME,
        },
    }


@app.post("/echo", summary="Echo — repeats what you send")
def echo(payload: dict):
    """
    Receives JSON and returns the same content.
    Useful for testing POST requests and verifying connectivity.
    """
    request_counter["total"] += 1
    return {
        "received": payload,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "message": "Data received successfully! ✅",
    }


# ═══════════════════════════════════════════════════════
# Direct execution (python app.py)
# ═══════════════════════════════════════════════════════
if __name__ == "__main__":
    import uvicorn

    print(f"🚀 Starting {APP_NAME} v{APP_VERSION} on port {APP_PORT}")
    uvicorn.run(app, host="0.0.0.0", port=APP_PORT)

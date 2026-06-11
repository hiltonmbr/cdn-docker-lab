# 📖 03 — Dockerfile & `.dockerignore`

> **Objective:** Learn how to create custom images with `Dockerfile`, understand each instruction, apply optimization best practices, and master `.dockerignore`.

---

## 📄 What is the Dockerfile?

The **Dockerfile** is a text file (no extension) that contains **sequential instructions** for building a Docker image. Think of it as an "automated recipe":

1. Starts from a **base image** (e.g., Python, Node, Alpine)
2. Installs dependencies
3. Copies the application code
4. Defines how the application will run

Each instruction generates a **layer** in the image's filesystem.

---

## 🧬 Complete Anatomy

Let's build a commented Dockerfile instruction by instruction:

```dockerfile
# ╔══════════════════════════════════════════════════════════╗
# ║  Dockerfile — Example Python API                        ║
# ╚══════════════════════════════════════════════════════════╝

# ── 1. BASE IMAGE ──
# We use python:3.12-slim (minimal Debian + Python)
# instead of python:3.12 (full version, ~900 MB unnecessary)
FROM python:3.12-slim

# ── 2. METADATA ──
# Labels are optional metadata — useful for organization
LABEL maintainer="your-email@example.com"
LABEL version="1.0"
LABEL description="Example API for the Docker Lab"

# ── 3. ENVIRONMENT VARIABLES ──
# ENV persists in the running container
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_PORT=8000

# ── 4. WORKING DIRECTORY ──
# Creates the directory if it doesn't exist and sets it as the container's "pwd"
WORKDIR /app

# ── 5. DEPENDENCIES (cache-friendly) ──
# We copy ONLY requirements.txt first.
# If it hasn't changed, Docker reuses the cache for this layer
# and doesn't reinstall dependencies on every build.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── 6. APPLICATION CODE ──
# We copy the rest of the code AFTER dependencies.
# Since code changes frequently, this layer is recreated,
# but previous layers come from cache (fast build! ⚡).
COPY . .

# ── 7. EXPOSED PORT ──
# EXPOSE is just documentation — it doesn't actually open the port.
# That's done by -p in docker run.
EXPOSE ${APP_PORT}

# ── 8. NON-ROOT USER ──
# Security best practice: never run as root in production
RUN adduser --disabled-password --gecos "" appuser
USER appuser

# ── 9. STARTUP COMMAND ──
# CMD defines the default command when running the container.
# It can be overridden in docker run.
CMD ["python", "app.py"]
```

---

## 📚 Instruction Reference

### Core Instructions

| Instruction | What it does | Example |
|---|---|---|
| `FROM` | Defines the base image (required, first instruction) | `FROM python:3.12-slim` |
| `WORKDIR` | Sets the working directory (creates if missing) | `WORKDIR /app` |
| `COPY` | Copies files/directories from host to image | `COPY . .` |
| `ADD` | Like COPY, but supports URLs and unpacks `.tar` | `ADD data.tar.gz /app/data/` |
| `RUN` | Executes a command during build (creates a new layer) | `RUN pip install flask` |
| `CMD` | Default command on start (can be overridden) | `CMD ["python", "app.py"]` |
| `ENTRYPOINT` | Fixed command (not easily overridden) | `ENTRYPOINT ["gunicorn"]` |

### Configuration Instructions

| Instruction | What it does | Example |
|---|---|---|
| `ENV` | Sets environment variable (persists in container) | `ENV APP_PORT=8000` |
| `ARG` | Build argument (does not persist in container) | `ARG PYTHON_VERSION=3.12` |
| `EXPOSE` | Documents the port the app uses (doesn't open it!) | `EXPOSE 8000` |
| `LABEL` | Image metadata | `LABEL version="1.0"` |
| `USER` | Sets the user that runs the commands | `USER appuser` |
| `VOLUME` | Declares a volume mount point | `VOLUME /app/data` |
| `HEALTHCHECK` | Container health check | See example below |

### `CMD` vs `ENTRYPOINT` — When to use each?

```dockerfile
# ── CMD: Default command, can be overridden ──
CMD ["python", "app.py"]
# docker run my-app                → runs "python app.py"
# docker run my-app python test.py → runs "python test.py" (overridden!)

# ── ENTRYPOINT: Fixed command, arguments are appended ──
ENTRYPOINT ["python"]
CMD ["app.py"]
# docker run my-app                → runs "python app.py"
# docker run my-app test.py        → runs "python test.py" (appended!)

# ── Common combination for CLIs ──
ENTRYPOINT ["gunicorn"]
CMD ["-b", "0.0.0.0:8000", "app:app"]
# docker run my-app                            → "gunicorn -b 0.0.0.0:8000 app:app"
# docker run my-app -b 0.0.0.0:9000 app:app   → overrides only the arguments
```

### `HEALTHCHECK` — Health Verification

```dockerfile
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1
```

Docker periodically checks if the container is healthy. Possible states:
- `healthy` — healthcheck passed ✅
- `unhealthy` — failed 3 consecutive times ❌
- `starting` — still in initial phase ⏳

---

## 🏗️ Multi-Stage Builds

Imagine you need to compile a Go application. The compiler takes 500 MB, but the final binary is only 10 MB. Without multi-stage, the final image carries the unnecessary 500 MB!

**Multi-stage build** solves this by using multiple `FROM` statements in the same Dockerfile:

```dockerfile
# ╔══════════════════════════════════════════════════╗
# ║  STAGE 1: Build (heavy image, with tools)       ║
# ╚══════════════════════════════════════════════════╝
FROM python:3.12 AS builder

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --target=/app/deps -r requirements.txt

# ╔══════════════════════════════════════════════════╗
# ║  STAGE 2: Runtime (light image, only essentials)║
# ╚══════════════════════════════════════════════════╝
FROM python:3.12-slim AS runtime

WORKDIR /app

# Copies ONLY the installed dependencies from the previous stage
COPY --from=builder /app/deps /usr/local/lib/python3.12/site-packages/

# Copies the code
COPY . .

# Final image: slim + code + deps. No compilers!
USER 1000
CMD ["python", "app.py"]
```

**Result:**

| | Without Multi-Stage | With Multi-Stage |
|---|---|---|
| **Size** | ~900 MB | ~170 MB |
| **Security** | Compilers, headers | Only runtime |
| **Attack surface** | Large | Minimal |

---

## 🚫 The `.dockerignore` File

### What is it?

When you run `docker build`, Docker sends **all the directory contents** (the "build context") to the daemon. `.dockerignore` excludes files from this context.

### Why is it important?

Without `.dockerignore`:

```
$ docker build -t app .
Sending build context to Docker daemon  450MB   ← 😱 node_modules, .git, data
```

With `.dockerignore`:

```
$ docker build -t app .
Sending build context to Docker daemon  2.5MB   ← ✅ Fast and clean
```

### Complete Commented Example

```text
# ═══════════════════════════════════════════════════
# .dockerignore
# ═══════════════════════════════════════════════════

# ── Version Control ──
# .git can have hundreds of MB of history
.git
.gitignore

# ── Dependencies (reinstalled by RUN) ──
__pycache__/
*.pyc
*.pyo
venv/
.venv/
node_modules/

# ── Environment Variables (SENSITIVE!) ──
# NEVER send passwords into the image
.env
.env.*
*.key
*.pem

# ── Documentation and Tests ──
docs/
tests/
*.md
LICENSE
CHANGELOG

# ── IDE and Editors ──
.vscode/
.idea/
*.swp
*.swo

# ── Docker (avoid confusion) ──
Dockerfile*
docker-compose*.yml

# ── Build Artifacts ──
dist/
build/
*.egg-info/

# ── Local Data ──
data/
output/
*.log
```

### Syntax Rules

| Pattern | Meaning | Example |
|---|---|---|
| `file` | Excludes file/directory with that name | `.git` |
| `*.ext` | Excludes by extension | `*.pyc` |
| `dir/` | Excludes entire directory | `node_modules/` |
| `!exception` | Re-includes something that was excluded | `!README.md` |
| `**/pattern` | Any depth | `**/*.log` |

**Example with exception:**
```text
# Exclude all .md files
*.md

# But keep README (exception)
!README.md
```

---

## ✅ Best Practices vs ❌ Anti-Patterns

### 1. Base Image

```dockerfile
# ✅ GOOD: Slim/alpine image (smaller, more secure)
FROM python:3.12-slim

# ❌ BAD: Full image (900 MB of unnecessary stuff)
FROM python:3.12

# ❌ TERRIBLE: Floating tag in production
FROM python:latest
```

### 2. COPY Order (Layer Cache)

```dockerfile
# ✅ GOOD: Dependencies first, code later
COPY requirements.txt .          # ← Changes rarely
RUN pip install -r requirements.txt
COPY . .                         # ← Changes frequently
# Result: When only code changes, pip install comes from cache! ⚡

# ❌ BAD: Everything together
COPY . .                         # ← Any code change...
RUN pip install -r requirements.txt  # ← ...invalidates this layer too 🐌
```

### 3. Grouping RUN

```dockerfile
# ✅ GOOD: Group related commands (1 layer)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
      curl \
      ca-certificates && \
    rm -rf /var/lib/apt/lists/*

# ❌ BAD: Multiple RUNs for the same goal (3 layers)
RUN apt-get update
RUN apt-get install -y curl ca-certificates
RUN rm -rf /var/lib/apt/lists/*
```

### 4. Security

```dockerfile
# ✅ GOOD: Create non-root user
RUN adduser --disabled-password --gecos "" appuser
USER appuser
CMD ["python", "app.py"]

# ❌ BAD: Run as root (default)
CMD ["python", "app.py"]  # ← Running as root!
```

### 5. Clean Up in the Same Layer

```dockerfile
# ✅ GOOD: Clean up in the same layer that installed
RUN pip install --no-cache-dir -r requirements.txt

# ✅ GOOD: Remove apt cache in the same layer
RUN apt-get update && \
    apt-get install -y curl && \
    rm -rf /var/lib/apt/lists/*

# ❌ BAD: Clean up in a separate layer (space already consumed!)
RUN apt-get update && apt-get install -y curl
RUN rm -rf /var/lib/apt/lists/*  # ← Does NOT reduce image size!
```

---

## 🧪 Quick Exercise

Given this Dockerfile, identify **3 issues**:

```dockerfile
FROM python:latest
COPY . .
WORKDIR /app
RUN pip install -r requirements.txt
RUN apt-get update
RUN apt-get install -y curl vim nano
EXPOSE 8000
CMD python app.py
```

<details>
<summary>🔍 See answer</summary>

1. **`FROM python:latest`** — Use a fixed tag (`python:3.12-slim`)
2. **`COPY . .` before `WORKDIR`** — The COPY will be at `/`, not `/app`. Invert the order.
3. **`COPY . .` before `pip install`** — Any code change breaks the dependency cache. Copy `requirements.txt` first.
4. **Three separate `RUN` statements** — Group into a single `RUN` with `&&`.
5. **`vim nano` installed** — Unnecessary in production; inflate the image.
6. **`CMD python app.py`** — Use the exec form: `CMD ["python", "app.py"]` (handles signals correctly).
7. **No `.dockerignore`** — Without it, `.git`, `__pycache__`, etc. are copied.
8. **No `USER`** — The application runs as root.

</details>

---

**← Previous:** [02 — Essential Commands](02-essential-commands.md) | **Next:** [04 — Volumes and Persistence](04-volumes-and-persistence.md) →

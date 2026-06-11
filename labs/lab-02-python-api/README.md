# 🧪 Lab 02 — Python API with Dockerfile

> **Objective:** Create a custom Docker image from a `Dockerfile`, build it, run it, and test it. This is approach **(b)** — locally compiled images.

> **Prerequisite:** Docker installed. Completing [Lab 01](../lab-01-hello-docker/README.md) is recommended.

> **Estimated time:** 25 minutes

---

## 📋 What you will practice

- [x] Understand each Dockerfile instruction
- [x] Build an image with `docker build`
- [x] Run and test the API
- [x] Understand `.dockerignore`
- [x] Inspect layers and optimize the build

---

## 📁 Lab Structure

```
lab-02-python-api/
├── app.py              ← API code (FastAPI)
├── requirements.txt    ← Python dependencies
├── Dockerfile          ← Recipe to build the image
├── .dockerignore       ← Files excluded from build
└── README.md           ← You are here
```

---

## 🔬 Step 1 — Understand the Code

### `app.py`

The API has 4 endpoints:

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Home page with API info |
| `/health` | GET | Health check (used by Docker) |
| `/info` | GET | Environment and hostname info |
| `/echo` | POST | Receives JSON and returns it |

### `requirements.txt`

Only two dependencies with **pinned** versions:

```
fastapi==0.115.0
uvicorn[standard]==0.34.0
```

> 💡 **Why pin versions?** If you use `fastapi` without a version, today you may install 0.115.0, but tomorrow 0.116.0 with breaking changes. Pinning ensures the build is **reproducible**.

---

## 🔬 Step 2 — Understand the Dockerfile

Open the [Dockerfile](Dockerfile) and read the comments. Here is the visual summary:

```
┌──────────────────────────────────────────────┐
│  FROM python:3.12-slim                       │ Layer 1: OS + Python (~155 MB)
├──────────────────────────────────────────────┤
│  COPY requirements.txt .                     │ Layer 2: Deps file (~1 KB)
│  RUN pip install --no-cache-dir -r ...       │ Layer 3: Libraries (~30 MB)
├──────────────────────────────────────────────┤
│  COPY app.py .                               │ Layer 4: Code (~3 KB)
├──────────────────────────────────────────────┤
│  RUN adduser appuser                         │ Layer 5: Non-root user
│  USER appuser                                │
│  CMD ["python", "app.py"]                    │ Startup command
└──────────────────────────────────────────────┘
```

**Order matters!** Dependencies (`requirements.txt`) change rarely. Code (`app.py`) changes frequently. By copying dependencies BEFORE the code:
- If you only change the code → layers 1-3 come from **cache** → build in **seconds** ⚡
- If you change dependencies → layers 3-5 are recreated → slower build (expected)

---

## 🔬 Step 3 — Understand `.dockerignore`

Open the [.dockerignore](.dockerignore). Without it:

```
$ docker build -t api .
Sending build context to Docker daemon  450MB   😱
```

With it:

```
$ docker build -t api .
Sending build context to Docker daemon  5.12kB  ✅
```

`.dockerignore` excludes `.git`, `__pycache__`, `venv` and other files that don't need to be in the image.

---

## 🔬 Step 4 — Build the Image

```bash
# Navigate to this lab's directory
cd labs/lab-02-python-api

# Build the image
docker build -t docker-lab-api:1.0 .
```

**Expected output (summarized):**

```
[+] Building 15.3s (12/12) FINISHED
 => [1/6] FROM python:3.12-slim
 => [2/6] WORKDIR /app
 => [3/6] COPY requirements.txt .
 => [4/6] RUN pip install --no-cache-dir -r requirements.txt
 => [5/6] COPY app.py .
 => [6/6] RUN adduser --disabled-password --gecos "" appuser
 => exporting to image
 => => naming to docker.io/library/docker-lab-api:1.0
```

### Verify the created image

```bash
docker images docker-lab-api

# REPOSITORY       TAG   IMAGE ID       SIZE
# docker-lab-api   1.0   abc123def456   195MB
```

### Test the cache (second build)

```bash
# Run the build again WITHOUT changing anything
docker build -t docker-lab-api:1.0 .

# Expected output — all layers come from CACHED! 🚀
# => CACHED [2/6] WORKDIR /app
# => CACHED [3/6] COPY requirements.txt .
# => CACHED [4/6] RUN pip install ...
# => CACHED [5/6] COPY app.py .
```

---

## 🔬 Step 5 — Run the Container

```bash
docker run -d \
  --name my-api \
  -p 8000:8000 \
  docker-lab-api:1.0
```

### Verify

```bash
# Check if it's running
docker ps

# View logs
docker logs my-api
# → 🚀 Starting Docker Lab API v1.0.0 on port 8000
# → INFO:     Uvicorn running on http://0.0.0.0:8000
```

---

## 🔬 Step 6 — Test the API

### Via `curl`

```bash
# Root endpoint
curl http://localhost:8000
# → {"message":"🐳 Welcome to Docker Lab API!", ...}

# Health check
curl http://localhost:8000/health
# → {"status":"healthy","timestamp":"2026-05-31T..."}

# Info (note the hostname — it's the container ID!)
curl http://localhost:8000/info
# → {"hostname":"a1b2c3d4e5f6", ...}

# Echo (POST with JSON)
curl -X POST http://localhost:8000/echo \
  -H "Content-Type: application/json" \
  -d '{"name": "Docker Lab Student", "grade": 10}'
# → {"received":{"name":"Docker Lab Student","grade":10}, ...}
```

### Via Browser

Access: **http://localhost:8000/docs**

FastAPI automatically generates an **interactive documentation** (Swagger UI) where you can test all endpoints through the browser! 🎉

---

## 🔬 Step 7 — Explore

### Inspect image layers

```bash
docker history docker-lab-api:1.0

# Shows each layer, the command that created it, and its size
```

### Verify healthcheck

```bash
# View container health status
docker inspect --format='{{.State.Health.Status}}' my-api
# → healthy ✅

# View last check details
docker inspect --format='{{json .State.Health}}' my-api | python -m json.tool
```

### Verify it runs as non-root

```bash
docker exec my-api whoami
# → appuser (not root! ✅)
```

### Override the CMD

```bash
# Instead of starting the API, open a Python shell
docker run --rm -it docker-lab-api:1.0 python -c "print('I overrode the CMD!')"
# → I overrode the CMD!
```

---

## 🔬 Step 8 — Customize via Environment Variables

The Dockerfile defines variables with `ENV`, but you can override them in `docker run`:

```bash
# Stop the current container
docker rm -f my-api

# Start with custom name and version
docker run -d \
  --name my-api-v2 \
  -p 8000:8000 \
  -e APP_NAME="My Custom API" \
  -e APP_VERSION="2.0.0-beta" \
  docker-lab-api:1.0

# Verify
curl http://localhost:8000
# → {"message":"🐳 Welcome to My Custom API!", "version":"2.0.0-beta", ...}
```

---

## 🧹 Cleanup

```bash
docker rm -f my-api my-api-v2 2>/dev/null
# The image can be kept for use in the next labs
```

---

## ✅ What we learned

| Concept | Detail |
|---|---|
| `Dockerfile` | Recipe for building custom images |
| `docker build -t name:tag .` | Builds the image |
| `.dockerignore` | Excludes files from build context |
| Layer cache | Dependencies before code = fast build |
| `HEALTHCHECK` | Docker checks if container is healthy |
| `USER appuser` | Don't run as root (security) |
| `-e KEY=value` | Override environment variables |

---

**← Previous:** [Lab 01 — Hello Docker](../lab-01-hello-docker/README.md) | **Next:** [Lab 03 — Compose Fullstack](../lab-03-compose-fullstack/README.md) →

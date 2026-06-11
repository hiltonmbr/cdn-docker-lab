# 📖 02 — Essential Docker Commands

> **Objective:** A quick reference guide with the most commonly used commands in daily work. Each command includes syntax, important flags, practical examples, and expected output.

---

## 🖼️ Image Commands

Images are the templates from which containers are created.

### `docker pull` — Download an image

Downloads an image from Docker Hub (or another registry) to the local disk, without running it.

```bash
# Syntax
docker pull <image>:<tag>

# Examples
docker pull nginx:latest          # Nginx, latest version
docker pull python:3.12-slim      # Python slim (recommended)
docker pull postgres:16            # PostgreSQL 16
docker pull alpine:3.20            # Ultra-light Linux (~5 MB)
```

**Expected output:**
```
3.12-slim: Pulling from library/python
a2abf6c4d29d: Pull complete
286a406eb3e0: Pull complete
Status: Downloaded newer image for python:3.12-slim
```

> 💡 **Note:** You don't need to `pull` manually. `docker run` downloads the image automatically if it doesn't exist locally. `pull` is useful for pre-downloading images (e.g., before a class without internet).

---

### `docker images` — List local images

Shows all images stored on your disk.

```bash
# List all images
docker images

# Filter by name
docker images python

# Compact format (IDs only)
docker images -q
```

**Expected output:**
```
REPOSITORY   TAG          IMAGE ID       CREATED       SIZE
python       3.12-slim    a1b2c3d4e5f6   2 days ago    155MB
nginx        latest       f6g7h8i9j0k1   1 week ago    187MB
postgres     16           l2m3n4o5p6q7   3 days ago    432MB
```

---

### `docker rmi` — Remove an image

Removes an image from the local disk. Fails if any container (even stopped) is using it.

```bash
# Remove by name:tag
docker rmi python:3.12-slim

# Remove by ID
docker rmi a1b2c3d4e5f6

# Force removal (even with stopped containers)
docker rmi -f python:3.12-slim

# Remove ALL unused images
docker image prune -a
```

---

### `docker inspect` — Image details

Displays full metadata in JSON: layers, environment variables, exposed ports, default command, etc.

```bash
docker inspect python:3.12-slim

# Extract specific info with Go template
docker inspect --format '{{.Config.Cmd}}' python:3.12-slim
# Output: [python3]

docker inspect --format '{{.Architecture}}' python:3.12-slim
# Output: amd64
```

---

### `docker history` — Layer history

Shows each layer of the image, the command that created it, and its size.

```bash
docker history python:3.12-slim
```

**Expected output:**
```
IMAGE          CREATED       CREATED BY                                      SIZE
a1b2c3d4e5f6   2 days ago   CMD ["python3"]                                 0B
<missing>      2 days ago   RUN pip install --upgrade pip                    12MB
<missing>      2 days ago   ENV PATH=/usr/local/bin:/usr/local/sbin:...      0B
<missing>      3 days ago   RUN apt-get update && apt-get install ...        45MB
...
```

---

## 🔨 Build Commands

### `docker build` — Build an image

Creates an image from a `Dockerfile`.

```bash
# Basic syntax (. = directory with the Dockerfile)
docker build -t <name>:<tag> .

# Examples
docker build -t my-api:1.0 .                  # Build with tag
docker build -t my-api:latest -t my-api:1.0 .  # Two tags at once
docker build -f Dockerfile.prod -t api:prod .   # Alternative Dockerfile
docker build --no-cache -t my-api:1.0 .        # Ignore cache (full rebuild)
docker build --build-arg VERSION=3.12 -t app .  # Pass build argument
```

**Important flags:**

| Flag | Purpose |
|---|---|
| `-t name:tag` | Names and versions the image |
| `-f file` | Uses a Dockerfile with a different name |
| `--no-cache` | Rebuilds all layers (ignores cache) |
| `--build-arg K=V` | Passes variables to build (`ARG` in Dockerfile) |
| `--target stage` | Builds up to a specific stage (multi-stage) |
| `--platform` | Specifies platform (e.g., `linux/amd64`) |

---

### `docker tag` — Create an alias for an image

Adds a new name/tag to an existing image (doesn't create a copy).

```bash
# Rename locally
docker tag my-api:1.0 my-api:latest

# Prepare for push to private registry
docker tag my-api:1.0 myuser/my-api:1.0
```

---

### `docker push` — Push to a registry

Publishes the image to Docker Hub (or another registry). Requires prior `docker login`.

```bash
docker login                                    # Authenticate to Docker Hub
docker push myuser/my-api:1.0                   # Push image
```

---

## 📦 Container Commands

### `docker run` — Create and start a container

The most used Docker command. Creates a container from an image and starts it.

```bash
# Syntax
docker run [options] <image> [command]

# ── Common Examples ──

# Run in background (daemon) with mapped port
docker run -d --name my-nginx -p 8080:80 nginx:latest

# Run interactively (opens terminal inside the container)
docker run -it --name my-ubuntu ubuntu:24.04 bash

# With environment variables
docker run -d --name my-pg \
  -e POSTGRES_PASSWORD=secret \
  -e POSTGRES_DB=mydb \
  postgres:16

# With volume (data persistence)
docker run -d --name my-pg \
  -v pgdata:/var/lib/postgresql/data \
  -p 5432:5432 \
  postgres:16

# With bind mount (development — edit on host, run in container)
docker run -d --name app \
  -v $(pwd)/src:/app/src \
  -p 8000:8000 \
  my-api:1.0

# With custom network
docker run -d --name app --network my-network my-api:1.0

# Remove container automatically on stop
docker run --rm alpine:3.20 echo "Hello and goodbye!"

# Limit resources (CPU and memory)
docker run -d --name app \
  --memory=512m --cpus=1.0 \
  my-api:1.0
```

**Essential flags:**

| Flag | Purpose | Example |
|---|---|---|
| `-d` | Run in background (detached) | `-d` |
| `-it` | Interactive mode + terminal | `-it ubuntu bash` |
| `--name` | Friendly container name | `--name my-app` |
| `-p host:container` | Map port | `-p 8080:80` |
| `-e VAR=value` | Set environment variable | `-e DB_HOST=postgres` |
| `-v name:/path` | Mount named volume | `-v pgdata:/var/lib/...` |
| `-v /local:/path` | Bind mount (host directory) | `-v $(pwd):/app` |
| `--network` | Connect to a network | `--network my-network` |
| `--rm` | Remove container on stop | `--rm` |
| `--restart` | Restart policy | `--restart unless-stopped` |
| `--memory` | Memory limit | `--memory=512m` |
| `--cpus` | CPU limit | `--cpus=1.5` |

---

### `docker ps` — List containers

```bash
# Running containers
docker ps

# ALL containers (including stopped)
docker ps -a

# Just IDs
docker ps -q

# Custom format
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
```

**Expected output:**
```
CONTAINER ID   IMAGE          COMMAND                  STATUS          PORTS                  NAMES
a1b2c3d4e5f6   nginx:latest   "/docker-entrypoint.…"   Up 5 minutes   0.0.0.0:8080->80/tcp   my-nginx
```

---

### `docker logs` — View container logs

```bash
# View all logs
docker logs my-nginx

# Follow logs in real-time (like tail -f)
docker logs -f my-nginx

# Last 50 lines
docker logs --tail 50 my-nginx

# With timestamps
docker logs -t my-nginx

# Combine: last 20 lines + follow + timestamps
docker logs -f -t --tail 20 my-nginx
```

---

### `docker exec` — Execute command inside a container

Runs a command in a container **that is already running**.

```bash
# Open a bash shell inside the container
docker exec -it my-nginx bash

# Run a one-off command
docker exec my-pg psql -U postgres -d mydb -c "SELECT 1;"

# List files inside the container
docker exec my-nginx ls -la /usr/share/nginx/html/

# Check environment variables
docker exec my-pg env | grep POSTGRES
```

> 💡 **Tip:** `docker exec` is essential for debugging. When something doesn't work, go inside the container and investigate!

---

### Lifecycle: `stop`, `start`, `restart`, `rm`

```bash
# Stop a container (sends SIGTERM, waits 10s, then SIGKILL)
docker stop my-nginx

# Start a stopped container
docker start my-nginx

# Restart
docker restart my-nginx

# Remove a stopped container
docker rm my-nginx

# Force remove (even if running)
docker rm -f my-nginx

# Remove ALL stopped containers
docker container prune
```

**Lifecycle diagram:**

```
                docker run
     [Image] ──────────────► [Running]
                                 │
                    docker stop  │  docker start
                        ┌────────┼────────┐
                        ▼                 │
                   [Stopped] ──────────────┘
                        │
               docker rm│
                        ▼
                  [Removed]
```

---

## 💾 Volume Commands

Volumes persist data beyond the container lifecycle. Details in [04-volumes-and-persistence.md](04-volumes-and-persistence.md).

```bash
# ── Create ──
docker volume create my-data

# ── List ──
docker volume ls

# ── Inspect (see where it is on disk) ──
docker volume inspect my-data

# ── Remove ──
docker volume rm my-data

# ── Remove all unused volumes ──
docker volume prune

# ── Use when creating a container ──
docker run -v my-data:/app/data my-api:1.0
```

---

## 🌐 Network Commands

Networks enable communication between containers. Details in [05-networks.md](05-networks.md).

```bash
# ── Create ──
docker network create my-network

# ── List ──
docker network ls

# ── Inspect (see connected containers, IPs) ──
docker network inspect my-network

# ── Connect existing container to a network ──
docker network connect my-network my-app

# ── Disconnect ──
docker network disconnect my-network my-app

# ── Remove ──
docker network rm my-network

# ── Remove all unused networks ──
docker network prune
```

---

## 🧹 Cleanup Commands (System)

Over time, old images, stopped containers, and orphan volumes accumulate disk space.

```bash
# View Docker disk usage
docker system df

# Expected output:
# TYPE            TOTAL   ACTIVE   SIZE      RECLAIMABLE
# Images          15      3        4.2GB     3.1GB (73%)
# Containers      8       2        125MB     95MB (76%)
# Local Volumes   5       2        1.8GB     800MB (44%)

# Safe cleanup (removes only unused items, asks for confirmation)
docker system prune

# Aggressive cleanup (removes ALL unused, including images)
docker system prune -a

# Cleanup with volumes (also removes orphan volumes — CAUTION!)
docker system prune -a --volumes
```

> ⚠️ **Caution:** `docker system prune -a --volumes` is irreversible. Database data in volumes will be permanently lost!

---

## 📋 Summary Table

### Images
| Command | Action |
|---|---|
| `docker pull img:tag` | Download image |
| `docker images` | List local images |
| `docker rmi img:tag` | Remove image |
| `docker inspect img` | Metadata (JSON) |
| `docker history img` | Layer history |
| `docker image prune -a` | Remove unused images |

### Build
| Command | Action |
|---|---|
| `docker build -t name:tag .` | Build image |
| `docker tag source dest` | Create alias/tag |
| `docker push user/img:tag` | Push to registry |

### Containers
| Command | Action |
|---|---|
| `docker run [opts] img` | Create and start |
| `docker ps` / `docker ps -a` | List (running / all) |
| `docker logs [-f] name` | View logs |
| `docker exec -it name bash` | Interactive terminal |
| `docker stop name` | Stop |
| `docker start name` | Start (stopped) |
| `docker rm [-f] name` | Remove |
| `docker container prune` | Remove all stopped |

### Volumes
| Command | Action |
|---|---|
| `docker volume create name` | Create volume |
| `docker volume ls` | List |
| `docker volume inspect name` | Details |
| `docker volume rm name` | Remove |
| `docker volume prune` | Remove unused |

### Networks
| Command | Action |
|---|---|
| `docker network create name` | Create network |
| `docker network ls` | List |
| `docker network inspect name` | Details |
| `docker network connect net ctn` | Connect container |
| `docker network rm name` | Remove |

### System
| Command | Action |
|---|---|
| `docker system df` | Disk usage |
| `docker system prune [-a]` | Cleanup |
| `docker info` | Docker Engine info |
| `docker version` | Docker version |

---

**← Previous:** [01 — Fundamentals](01-fundamentals.md) | **Next:** [03 — Dockerfile & .dockerignore](03-dockerfile-guide.md) →

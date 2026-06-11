# 📖 06 — Docker Compose

> **Objective:** Master Docker Compose to orchestrate multi-container environments with a single YAML file and a single command.

---

## 🤯 The Problem: Manual Multi-Container

In the real world, an application is rarely a single container. A typical project involves:

- **PostgreSQL** (database)
- **Redis** (cache)
- **Python API** (backend)
- **pgAdmin** (database management)

To start everything manually, you would need **four `docker run` commands**, each with a dozen flags:

```bash
# 😵 Do this every time? No, thanks.
docker network create my-network

docker run -d --name postgres --network my-network \
  -e POSTGRES_PASSWORD=secret -e POSTGRES_DB=project \
  -v pgdata:/var/lib/postgresql/data postgres:16

docker run -d --name redis --network my-network redis:7-alpine

docker run -d --name api --network my-network \
  -e DATABASE_HOST=postgres -e REDIS_HOST=redis \
  -p 8000:8000 my-api:1.0

docker run -d --name pgadmin --network my-network \
  -e PGADMIN_DEFAULT_EMAIL=admin@lab.com \
  -e PGADMIN_DEFAULT_PASSWORD=admin \
  -p 5050:80 dpage/pgadmin4
```

And to stop everything? Four `docker stop` + four `docker rm`. Error-prone and impossible to version.

---

## 🐙 The Solution: Docker Compose

**Docker Compose** transforms those four commands into a single `docker-compose.yml` file:

```yaml
services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: secret
      POSTGRES_DB: project
    volumes:
      - pgdata:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine

  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      DATABASE_HOST: postgres
      REDIS_HOST: redis
    depends_on:
      - postgres
      - redis

  pgadmin:
    image: dpage/pgadmin4
    ports:
      - "5050:80"
    environment:
      PGADMIN_DEFAULT_EMAIL: admin@lab.com
      PGADMIN_DEFAULT_PASSWORD: admin

volumes:
  pgdata:
```

**One command to start everything:**
```bash
docker compose up -d
```

**One command to stop everything:**
```bash
docker compose down
```

---

## 📄 Anatomy of `docker-compose.yml`

The file is divided into well-defined sections:

```yaml
# ╔══════════════════════════════════════════════════════════╗
# ║  docker-compose.yml — Complete Structure                ║
# ╚══════════════════════════════════════════════════════════╝

# ── SERVICES ──
# Each service = one container (or replicas of one container)
services:

  service-name:
    # ┌── Image Source (choose ONE) ──┐
    image: image:tag           # Ready-made image from Hub
    # OR
    build:                      # Build from Dockerfile
      context: ./directory      # Directory with Dockerfile
      dockerfile: Dockerfile    # File name (default: Dockerfile)

    # ┌── Configuration ──┐
    ports:                      # Port mapping
      - "8080:80"               # host:container
    environment:                # Environment variables
      KEY: value
    env_file:                   # Load variables from file
      - .env
    volumes:                    # Volume mounts
      - volume-name:/path       # Named volume
      - ./local:/path           # Bind mount
    networks:                   # Specific networks
      - backend-network

    # ┌── Dependencies and Health ──┐
    depends_on:                 # Startup order
      - another-service
    healthcheck:                # Health check
      test: ["CMD", "curl", "-f", "http://localhost/health"]
      interval: 30s
      timeout: 5s
      retries: 3
    restart: unless-stopped     # Restart policy

    # ┌── Resources ──┐
    deploy:
      resources:
        limits:
          memory: 512M
          cpus: "1.0"

# ── VOLUMES ──
# Declaration of named volumes used in services
volumes:
  volume-name:

# ── NETWORKS ──
# Declaration of custom networks (optional)
networks:
  backend-network:
```

---

## 🎮 Essential Compose Commands

All commands must be run **in the directory** where `docker-compose.yml` is located.

### Start and Stop

```bash
# Start all services in background
docker compose up -d

# Start AND rebuild images (after Dockerfile changes)
docker compose up -d --build

# Start only a specific service (and its dependencies)
docker compose up -d api

# Stop all services (keeps volumes and networks)
docker compose down

# Stop AND remove volumes (⚠️ data lost!)
docker compose down -v

# Stop AND remove built images
docker compose down --rmi local
```

### Monitoring

```bash
# View running services
docker compose ps

# View logs from all services
docker compose logs

# Follow logs of a specific service in real-time
docker compose logs -f api

# View logs with timestamps
docker compose logs -t api

# Last 50 lines of each service
docker compose logs --tail 50
```

### Interaction

```bash
# Run command inside a service
docker compose exec postgres psql -U postgres

# Open bash shell
docker compose exec api bash

# Run a one-off command (creates temporary container)
docker compose run --rm api python manage.py migrate
```

### Management

```bash
# Restart a service
docker compose restart api

# Stop a service without removing it
docker compose stop api

# Start a stopped service
docker compose start api

# View resource usage (CPU, memory)
docker compose top

# Validate docker-compose.yml syntax
docker compose config
```

---

## 🔧 Advanced Features

### `depends_on` — Startup Order

```yaml
services:
  api:
    build: .
    depends_on:
      - postgres    # Postgres starts BEFORE the API
      - redis       # Redis starts BEFORE the API

  postgres:
    image: postgres:16

  redis:
    image: redis:7-alpine
```

> ⚠️ **Caution:** `depends_on` guarantees the container **starts**, but not that the service is **ready**. PostgreSQL may take seconds to accept connections after starting. For that, use `healthcheck`.

### `depends_on` with `healthcheck` (Recommended)

```yaml
services:
  api:
    build: .
    depends_on:
      postgres:
        condition: service_healthy   # ← Waits for the DB to be READY
      redis:
        condition: service_started   # ← Only waits for start

  postgres:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: secret
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 3s
      retries: 5
```

### `env_file` — Environment Variables from File

Instead of putting passwords directly in YAML (which goes to Git!), use a `.env` file:

```bash
# .env (DO NOT version — add to .gitignore!)
POSTGRES_PASSWORD=super-secret-2026
POSTGRES_DB=production
API_SECRET_KEY=my-secret-key
```

```yaml
# docker-compose.yml
services:
  postgres:
    image: postgres:16
    env_file:
      - .env           # Loads all variables from the file

  api:
    build: .
    env_file:
      - .env
    environment:        # These take priority over env_file
      DEBUG: "false"
```

### `restart` — Restart Policy

```yaml
services:
  api:
    build: .
    restart: unless-stopped    # Auto-restart, unless manually stopped

# Options:
#   no              → Never restart (default)
#   always          → Always restart (including after host reboot)
#   on-failure      → Restart only if container exits with error
#   unless-stopped  → Like "always", but stops if you use docker stop
```

### `build` with Arguments

```yaml
services:
  api:
    build:
      context: ./api                # Directory with code and Dockerfile
      dockerfile: Dockerfile.prod   # Specific Dockerfile
      args:                         # Build arguments (ARG in Dockerfile)
        PYTHON_VERSION: "3.12"
        ENV: production
    image: my-api:prod              # Name of the built image
```

### `profiles` — Optional Services

```yaml
services:
  api:
    build: .
    ports:
      - "8000:8000"
    # No profile → always starts

  postgres:
    image: postgres:16
    # No profile → always starts

  pgadmin:
    image: dpage/pgadmin4
    ports:
      - "5050:80"
    profiles:
      - debug            # ← Only starts if "debug" profile is enabled

  redis-commander:
    image: rediscommander/redis-commander
    profiles:
      - debug            # ← Only starts with "debug" profile
```

```bash
# Start only services without profile (api + postgres)
docker compose up -d

# Start EVERYTHING, including debug services
docker compose --profile debug up -d
```

---

## 🏗️ Compose: Build vs Image

You can mix services that use ready-made Hub images with services that build local images:

```yaml
services:
  # ── Ready-made image from Hub (no build) ──
  postgres:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: secret

  # ── Locally built image ──
  api:
    build:
      context: ./api
    ports:
      - "8000:8000"
    depends_on:
      - postgres
```

```bash
# Start (builds images automatically on first use)
docker compose up -d

# Force rebuild after Dockerfile or code changes
docker compose up -d --build

# Only build without starting
docker compose build

# Rebuild a specific service
docker compose build api
```

---

## 📋 Compose Command Summary

| Command | Action |
|---|---|
| `docker compose up -d` | Start all services in background |
| `docker compose up -d --build` | Start with image rebuild |
| `docker compose down` | Stop and remove containers (keeps volumes) |
| `docker compose down -v` | Stop and remove everything (⚠️ including volumes) |
| `docker compose ps` | List running services |
| `docker compose logs -f [svc]` | View logs in real-time |
| `docker compose exec svc cmd` | Run command in running service |
| `docker compose run --rm svc cmd` | Run a one-off command |
| `docker compose restart [svc]` | Restart service |
| `docker compose config` | Validate YAML syntax |
| `docker compose build` | Build images without starting |
| `docker compose top` | View running processes |

---

## 🧪 Quick Exercise

Create a `docker-compose.yml` for the following scenario:
- A **PostgreSQL 16** with database `store`, password `store123`, persistent volume
- A **pgAdmin** on port `5050`, with login `admin@lab.com` / `admin`
- pgAdmin should depend on PostgreSQL

<details>
<summary>🔍 See answer</summary>

```yaml
services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: store123
      POSTGRES_DB: store
    volumes:
      - pgdata:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
      retries: 5

  pgadmin:
    image: dpage/pgadmin4
    ports:
      - "5050:80"
    environment:
      PGADMIN_DEFAULT_EMAIL: admin@lab.com
      PGADMIN_DEFAULT_PASSWORD: admin
    depends_on:
      postgres:
        condition: service_healthy

volumes:
  pgdata:
```

```bash
docker compose up -d
# Access: http://localhost:5050
# Login: admin@lab.com / admin
# Register server: host=postgres, port=5432, user=postgres, password=store123
```

</details>

---

**← Previous:** [05 — Networks](05-networks.md) | **Next:** [Lab 01 — Hello Docker](../labs/lab-01-hello-docker/README.md) →

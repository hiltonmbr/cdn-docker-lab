# 📖 04 — Volumes and Data Persistence

> **Objective:** Understand why data inside containers is ephemeral, learn the types of volumes, and master data persistence with practical examples.

---

## ⚡ The Problem: Ephemeral Data

By default, everything a container writes to its filesystem is **temporary**. When the container is removed (`docker rm`), its data goes with it.

### Practical Demonstration

```bash
# 1. Create a container and write a file inside it
docker run -it --name test alpine:3.20 sh
echo "Important data!" > /tmp/my-file.txt
cat /tmp/my-file.txt   # → "Important data!"
exit

# 2. The container stopped, but still exists
docker ps -a | grep test   # → STATUS: Exited

# 3. Start again — the file is still there!
docker start -ai test
cat /tmp/my-file.txt   # → "Important data!" ✅

# 4. But if we REMOVE the container...
exit
docker rm test

# 5. Create a new container with the same image
docker run -it --name test2 alpine:3.20 sh
cat /tmp/my-file.txt   # → "No such file or directory" ❌
```

**Conclusion:** Data survives `stop`/`start`, but **does not survive `rm`**.

> 💡 This is **intentional** — containers are disposable by design. But real applications (databases, uploads, ML models) need data to persist. The solution is **Volumes**.

---

## 📦 Types of Persistent Storage

Docker offers three mechanisms for persisting data:

```
┌─────────────────────────────────────────────────────────────┐
│                    Host System                              │
│                                                             │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │   Named     │  │  Bind Mount  │  │      tmpfs       │   │
│  │   Volume    │  │              │  │    (Linux only)  │   │
│  │             │  │              │  │                  │   │
│  │ /var/lib/   │  │ /home/user/  │  │   (RAM memory)   │   │
│  │ docker/     │  │ project/     │  │                  │   │
│  │ volumes/    │  │ src/         │  │                  │   │
│  │ pgdata/     │  │              │  │                  │   │
│  └──────┬──────┘  └──────┬───────┘  └────────┬─────────┘   │
│         │                │                    │             │
│  ═══════╪════════════════╪════════════════════╪═══════════  │
│         │                │                    │             │
│  ┌──────┴────────────────┴────────────────────┴──────────┐  │
│  │              Docker Container                          │  │
│  │  /var/lib/postgresql/data  ← named volume              │  │
│  │  /app/src                  ← bind mount                │  │
│  │  /app/cache                ← tmpfs                     │  │
│  └────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Comparison

| Type | Managed by | Use Case | Data survives `rm`? |
|---|---|---|---|
| **Named Volume** | Docker | Databases, production data | ✅ Yes |
| **Bind Mount** | You | Development (edit on host, run in container) | ✅ Yes (on host) |
| **tmpfs** | Kernel | Temporary cache, sensitive data in RAM | ❌ No (RAM) |

---

## 🔹 Named Volume (Recommended for Production)

Docker creates and manages the volume in `/var/lib/docker/volumes/`. You don't need to know the exact path — Docker handles it.

### Implicit Creation (in `docker run`)

```bash
# Docker creates the "pgdata" volume automatically if it doesn't exist
docker run -d \
  --name my-postgres \
  -e POSTGRES_PASSWORD=secret \
  -v pgdata:/var/lib/postgresql/data \
  -p 5432:5432 \
  postgres:16
```

### Explicit Creation

```bash
# Create the volume before using it
docker volume create pgdata

# Use the pre-created volume
docker run -d \
  --name my-postgres \
  -e POSTGRES_PASSWORD=secret \
  -v pgdata:/var/lib/postgresql/data \
  postgres:16
```

### Persistence Test

```bash
# 1. Start PostgreSQL with volume
docker run -d --name pg \
  -e POSTGRES_PASSWORD=secret \
  -v pgdata:/var/lib/postgresql/data \
  postgres:16

# 2. Create a table with data
docker exec -it pg psql -U postgres -c "
  CREATE TABLE students (id SERIAL, name TEXT);
  INSERT INTO students (name) VALUES ('Maria'), ('John'), ('Anna');
  SELECT * FROM students;
"
#  id | name
# ----+-------
#   1 | Maria
#   2 | John
#   3 | Anna

# 3. Remove the container (DESTROY the container!)
docker rm -f pg

# 4. Create a NEW container with the SAME volume
docker run -d --name pg2 \
  -e POSTGRES_PASSWORD=secret \
  -v pgdata:/var/lib/postgresql/data \
  postgres:16

# 5. The data survived! 🎉
docker exec -it pg2 psql -U postgres -c "SELECT * FROM students;"
#  id | name
# ----+-------
#   1 | Maria
#   2 | John
#   3 | Anna
```

> 💡 **Why this works:** The data is in the **volume** (`pgdata`), not in the container. Destroying the container does not affect the volume.

---

## 🔸 Bind Mount (Ideal for Development)

Maps a **specific host folder** into the container. Changes are reflected in **real time** both ways.

```bash
# Map the current directory to /app/src inside the container
docker run -d \
  --name dev-app \
  -v $(pwd)/src:/app/src \
  -p 8000:8000 \
  my-api:1.0
```

### Development Workflow with Bind Mount

```
  Your Editor (VS Code)          Docker Container
  ┌──────────────────┐         ┌──────────────────┐
  │  ~/project/src/  │ ◄─────► │  /app/src/       │
  │                  │  bind   │                  │
  │  app.py ✏️       │  mount  │  app.py          │
  │  utils.py        │         │  utils.py        │
  └──────────────────┘         └──────────────────┘
        │                              │
        │  Save file                   │  Server reloads
        │  in editor                   │  automatically
        ▼                              ▼
  Instant change               Visible result
  on host                      in browser
```

### Bind Mount vs Named Volume — When to use?

| Scenario | Recommendation |
|---|---|
| Database in production | 🔹 Named Volume |
| Development (hot-reload) | 🔸 Bind Mount |
| Share data between containers | 🔹 Named Volume |
| Extract generated artifacts (reports, charts) | 🔸 Bind Mount |
| Configurations that change between environments | 🔸 Bind Mount |

---

## 🔧 Managing Volumes

```bash
# ── List all volumes ──
docker volume ls

# Expected output:
# DRIVER    VOLUME NAME
# local     pgdata
# local     redis-data
# local     a1b2c3d4e5f6   ← anonymous volume (no name, hard to manage)

# ── Inspect a volume (see path on disk) ──
docker volume inspect pgdata

# Output (summarized):
# [
#   {
#     "Name": "pgdata",
#     "Mountpoint": "/var/lib/docker/volumes/pgdata/_data",
#     "Driver": "local",
#     "CreatedAt": "2026-05-31T10:00:00Z"
#   }
# ]

# ── Remove a specific volume ──
docker volume rm pgdata
# ⚠️ Fails if any container is using the volume

# ── Remove ALL unused volumes ──
docker volume prune
# ⚠️ CAUTION! Data from old databases will be permanently lost!
```

> ⚠️ **Golden rule:** Never run `docker volume prune` without first checking which volumes exist with `docker volume ls`. Database data may be irrecoverable!

---

## 🐙 Volumes in Docker Compose

In Compose, volumes are declared in the `volumes:` section of the file:

```yaml
services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: secret
    volumes:
      # Named volume: data persists between restarts
      - pgdata:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  app:
    build: .
    volumes:
      # Bind mount: development with hot-reload
      - ./src:/app/src
    ports:
      - "8000:8000"

# Required declaration of named volumes
volumes:
  pgdata:
    # driver: local  ← default, can omit
```

**Important:** Named volumes used in services must be declared in the top-level `volumes:` section (at the end of the file).

### `docker compose down` and Volumes

```bash
# Stops services but KEEPS the volumes (data preserved)
docker compose down

# Stops services AND REMOVES the volumes (data lost!)
docker compose down -v
#                    ↑ CAUTION with this flag!
```

---

## 📝 Summary

| Concept | Description |
|---|---|
| **Ephemeral data** | Data inside the container is lost when removed |
| **Named volume** | Managed by Docker, ideal for production and databases |
| **Bind mount** | Host folder mapped into the container, ideal for dev |
| **tmpfs** | Data in RAM, does not persist (temporary cache) |
| `docker volume ls` | List volumes |
| `docker volume inspect` | View details (disk path) |
| `docker volume prune` | ⚠️ Remove unused volumes |
| `docker compose down -v` | ⚠️ Removes containers AND volumes |

---

**← Previous:** [03 — Dockerfile & .dockerignore](03-dockerfile-guide.md) | **Next:** [05 — Networks](05-networks.md) →

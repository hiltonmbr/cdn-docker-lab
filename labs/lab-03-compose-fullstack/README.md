# 🧪 Lab 03 — Docker Compose Fullstack

> **Objective:** Orchestrate a complete environment with multiple services using Docker Compose: a custom Python API, a PostgreSQL database, and optionally pgAdmin.

> **Prerequisite:** [Lab 01](../lab-01-hello-docker/README.md) and [Lab 02](../lab-02-python-api/README.md) completed.

> **Estimated time:** 30 minutes

---

## 📋 What you will practice

- [x] Define multiple services in a `docker-compose.yml`
- [x] Combine a ready-made image (PostgreSQL) with a custom image (Python API)
- [x] Communication between containers via internal DNS
- [x] Data persistence with named volumes
- [x] `depends_on` with `healthcheck`
- [x] Profiles for optional services

---

## 📁 Lab Structure

```
lab-03-compose-fullstack/
├── api/
│   ├── app.py              ← FastAPI with task CRUD
│   ├── requirements.txt    ← Dependencies (FastAPI + psycopg2)
│   └── Dockerfile          ← Recipe for the API image
├── docker-compose.yml      ← Orchestration of the 3 services
└── README.md               ← You are here
```

---

## 🏗️ Architecture

```
  Internet / Browser
         │
         ├── http://localhost:8000 ──────► Python API (FastAPI)
         │                                     │
         │                               DNS: "postgres"
         │                                     │
         │                                     ▼
         │                                PostgreSQL 16
         │                                (volume: pgdata)
         │
         └── http://localhost:5050 ──────► pgAdmin (optional)
                                                │
                                          DNS: "postgres"
                                                │
                                                ▼
                                           PostgreSQL 16
```

**Key points:**
- The API connects to PostgreSQL using `postgres` as hostname (service name in Compose)
- PostgreSQL persists data in a named volume (`pgdata`)
- pgAdmin is **optional** — only starts with `--profile tools`

---

## 🔬 Step 1 — Understand `docker-compose.yml`

Open the [docker-compose.yml](docker-compose.yml) and note:

| Service | Source | Port | Function |
|---|---|---|---|
| `postgres` | Hub image (`postgres:16`) | 5432 | Database |
| `api` | Local build (`./api/Dockerfile`) | 8000 | REST API with CRUD |
| `pgadmin` | Hub image (`dpage/pgadmin4`) | 5050 | Web UI for the database |

### Internal DNS — The Magic of Compose

In the API, the database connection uses:

```python
DB_HOST = os.getenv("DB_HOST", "postgres")  # ← Service name!
```

And in `docker-compose.yml`:

```yaml
environment:
  DB_HOST: postgres    # ← Same as the service name "postgres:"
```

Docker Compose automatically creates a network and registers each service in the internal DNS. Thus, `postgres` resolves to the PostgreSQL container's IP, without you needing to know what it is.

---

## 🔬 Step 2 — Start the Environment

```bash
# Navigate to this lab's directory
cd labs/lab-03-compose-fullstack

# Start all services (builds the API image automatically)
docker compose up -d
```

**Expected output:**

```
[+] Building 12.5s (10/10) FINISHED
 => [api] ...
[+] Running 3/3
 ✔ Network lab-03-compose-fullstack_default  Created
 ✔ Container lab03-postgres                  Healthy
 ✔ Container lab03-api                       Started
```

### Verify

```bash
# View running services
docker compose ps

# Expected output:
# NAME             SERVICE    STATUS    PORTS
# lab03-postgres   postgres   running   0.0.0.0:5432->5432/tcp
# lab03-api        api        running   0.0.0.0:8000->8000/tcp
```

---

## 🔬 Step 3 — Test the API

### Via `curl`

```bash
# Home page
curl http://localhost:8000
# → {"message":"🐳 Fullstack API — Docker Compose Lab", ...}

# List tasks (3 example tasks already exist!)
curl http://localhost:8000/tasks
# → {"total":3, "tasks":[{"id":1,"title":"Study Docker",...}, ...]}

# Create a new task
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Master Docker Compose"}'
# → {"message":"Task created successfully! ✅", ...}

# Mark task as completed
curl -X PATCH http://localhost:8000/tasks/1/complete
# → {"message":"Task 'Study Docker' completed! 🎉", ...}

# Check health (API + database)
curl http://localhost:8000/health
# → {"status":"healthy","database":"connected", ...}
```

### Via Browser

- **Interactive documentation:** http://localhost:8000/docs
- **Health check:** http://localhost:8000/health

---

## 🔬 Step 4 — Test Data Persistence

This is the most important test: does data survive container destruction?

```bash
# 1. Create a custom task
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Task that must survive!"}'

# 2. Verify it exists
curl http://localhost:8000/tasks
# → Total: 5 (3 originals + "Master Docker Compose" + "Task that must survive!")

# 3. DESTROY all containers (but NOT the volumes!)
docker compose down

# 4. Verify: containers were removed
docker compose ps
# → (empty)

# 5. Start again
docker compose up -d

# 6. THE DATA PERSISTED! 🎉
curl http://localhost:8000/tasks
# → Total: 5 — same data as before!
```

> 💡 **Why it works:** PostgreSQL's data is in the `pgdata` volume, which survives `docker compose down`. Only `docker compose down -v` (with the `-v` flag) would remove the volumes.

---

## 🔬 Step 5 — pgAdmin (Optional)

pgAdmin is a web interface for managing PostgreSQL. It is configured with a `profile`:

```bash
# Start including pgAdmin
docker compose --profile tools up -d
```

### Access

1. Open: **http://localhost:5050**
2. Login: `admin@dockerlab.com` / `admin`
3. Click **"Add New Server"**
4. In the **General** tab: Name = `Docker Lab`
5. In the **Connection** tab:
   - Host: `postgres` (service name in Compose!)
   - Port: `5432`
   - Username: `postgres`
   - Password: `secret`
6. Click **Save**

Now you can view tables, run queries, and manage the database through a graphical interface! 🎉

---

## 🔬 Step 6 — View Logs

```bash
# Logs from all services
docker compose logs

# API only, in real-time
docker compose logs -f api

# PostgreSQL only
docker compose logs postgres
```

---

## 🔬 Step 7 — Rebuild After Changes

If you change the API code (`api/app.py`) or the Dockerfile:

```bash
# Rebuild and restart
docker compose up -d --build

# Or rebuild only the API
docker compose build api
docker compose up -d
```

---

## 🧹 Cleanup

```bash
# Stop everything (keeps data in the volume)
docker compose down

# Stop everything AND remove database data (⚠️ irreversible!)
# docker compose down -v
```

---

## ✅ What we learned

| Concept | Detail |
|---|---|
| `docker compose up -d` | Starts all services in background |
| `docker compose down` | Stops everything, keeps volumes |
| `build: context: ./api` | Compiles custom image in Compose |
| Internal DNS | Services find each other by name (`postgres`) |
| `depends_on + healthcheck` | API waits for the database to be ready |
| `profiles` | Optional services (`--profile tools`) |
| Named volumes | Data persists between `down`/`up` |
| `docker compose logs -f` | View logs in real-time |

---

**← Previous:** [Lab 02 — Python API](../lab-02-python-api/README.md) | **Next:** [Lab 04 — Volumes and Networks](../lab-04-volumes-and-networks/README.md) →

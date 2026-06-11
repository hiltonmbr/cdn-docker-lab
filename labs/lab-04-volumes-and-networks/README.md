# 🧪 Lab 04 — Volumes and Networks in Practice

> **Objective:** Test data persistence with volumes and container communication via Docker networks in a concrete way.

> **Prerequisite:** Concepts from [04 — Volumes and Persistence](../../docs/04-volumes-and-persistence.md) and [05 — Networks](../../docs/05-networks.md). [Lab 01](../lab-01-hello-docker/README.md) completed.

> **Estimated time:** 25 minutes

---

## 📋 What you will practice

- [x] Named volumes with PostgreSQL and Redis
- [x] Test persistence: destroy containers and verify data survives
- [x] Internal DNS: ping services by name
- [x] Inspect volumes and networks
- [x] Custom network with isolation

---

## 📁 Lab Structure

```
lab-04-volumes-and-networks/
├── docker-compose.yml    ← PostgreSQL + Redis + diagnostic container
└── README.md             ← You are here
```

### Architecture

```
┌───────── Network: lab04-backend ─────────────────────┐
│                                                       │
│  ┌──────────────┐  ┌───────────┐  ┌─────────────┐   │
│  │  PostgreSQL  │  │   Redis   │  │ Diagnostic  │   │
│  │    :5432     │  │   :6379   │  │  (Alpine)   │   │
│  │              │  │           │  │              │   │
│  └──────┬───────┘  └─────┬─────┘  └─────────────┘   │
│         │                │                           │
│    Volume:          Volume:                          │
│  lab04-pgdata     lab04-redis-data                   │
│                                                      │
└──────────────────────────────────────────────────────┘
```

---

## 🔬 Exercise 1: Start the Environment

```bash
# Navigate to this lab's directory
cd labs/lab-04-volumes-and-networks

# Start all services
docker compose up -d
```

### Verify

```bash
# View running services
docker compose ps

# Expected output:
# NAME                SERVICE       STATUS    PORTS
# lab04-postgres      postgres      running   0.0.0.0:5432->5432/tcp
# lab04-redis         redis         running   0.0.0.0:6379->6379/tcp
# lab04-diagnostico   diagnostico   running

# View created volumes
docker volume ls | grep lab04

# Expected output:
# DRIVER    VOLUME NAME
# local     lab04-pgdata
# local     lab04-redis-data

# View created network
docker network ls | grep lab04

# NETWORK ID     NAME            DRIVER    SCOPE
# a1b2c3d4e5f6   lab04-backend   bridge    local
```

---

## 🔬 Exercise 2: Test DNS and Networking

The `diagnostico` container is an Alpine Linux used for network testing.

```bash
# Install network utilities
docker exec lab04-diagnostico apk add --no-cache curl bind-tools

# Ping PostgreSQL by NAME (internal DNS)
docker exec lab04-diagnostico ping -c 3 postgres
# PING postgres (172.20.0.2): 56 data bytes
# 64 bytes from 172.20.0.2: seq=0 ttl=64 time=0.123 ms ✅

# Ping Redis by NAME
docker exec lab04-diagnostico ping -c 3 redis
# PING redis (172.20.0.3): 56 data bytes
# 64 bytes from 172.20.0.3: seq=0 ttl=64 time=0.098 ms ✅

# Resolve DNS to see the IP
docker exec lab04-diagnostico nslookup postgres
# Name:      postgres
# Address 1: 172.20.0.2 lab04-postgres.lab04-backend

# Inspect the network to see all containers
docker network inspect lab04-backend --format '{{range .Containers}}{{.Name}}: {{.IPv4Address}}{{"\n"}}{{end}}'
# lab04-postgres: 172.20.0.2/16
# lab04-redis: 172.20.0.3/16
# lab04-diagnostico: 172.20.0.4/16
```

> 💡 **Conclusion:** Containers on the same network automatically find each other by name via internal DNS. No need to know the IP!

---

## 🔬 Exercise 3: PostgreSQL Persistence

### 3.1 — Insert data

```bash
# Connect to PostgreSQL
docker exec -it lab04-postgres psql -U postgres -d lab_volumes

# Inside psql:
```

```sql
-- Create table
CREATE TABLE experiment (
    id SERIAL PRIMARY KEY,
    description TEXT NOT NULL,
    value DECIMAL(10,2),
    registered_at TIMESTAMP DEFAULT NOW()
);

-- Insert data
INSERT INTO experiment (description, value) VALUES
    ('Measurement A', 42.5),
    ('Measurement B', 73.2),
    ('Measurement C', 15.8);

-- Verify
SELECT * FROM experiment;

--  id | description   | value |     registered_at
-- ----+---------------+-------+------------------------
--   1 | Measurement A | 42.50 | 2026-05-31 12:00:00
--   2 | Measurement B | 73.20 | 2026-05-31 12:00:00
--   3 | Measurement C | 15.80 | 2026-05-31 12:00:00

-- Exit
\q
```

### 3.2 — Destroy and recreate

```bash
# DESTROY all containers (without -v → volumes preserved)
docker compose down

# Verify: containers removed, but volumes exist
docker volume ls | grep lab04
# local     lab04-pgdata       ← STILL EXISTS! ✅
# local     lab04-redis-data   ← STILL EXISTS! ✅

# Recreate everything
docker compose up -d

# Verify data survived
docker exec -it lab04-postgres psql -U postgres -d lab_volumes \
  -c "SELECT * FROM experiment;"

#  id | description   | value |     registered_at
# ----+---------------+-------+------------------------
#   1 | Measurement A | 42.50 | 2026-05-31 12:00:00  🎉
#   2 | Measurement B | 73.20 | 2026-05-31 12:00:00  🎉
#   3 | Measurement C | 15.80 | 2026-05-31 12:00:00  🎉
```

> ✅ **Conclusion:** The data survived the destruction of containers because it is in the **volume** `lab04-pgdata`, not in the container.

---

## 🔬 Exercise 4: Redis Persistence

### 4.1 — Insert data

```bash
# Connect to Redis
docker exec -it lab04-redis redis-cli
```

```redis
# Store data
SET student:1 "Maria Silva"
SET student:2 "João Santos"
SET student:3 "Ana Oliveira"

# Hash (more complex data structure)
HSET config:app name "Docker Lab" version "1.0" env "production"

# Verify
KEYS *
# 1) "student:1"
# 2) "student:2"
# 3) "student:3"
# 4) "config:app"

GET student:1
# "Maria Silva"

HGETALL config:app
# 1) "name"
# 2) "Docker Lab"
# 3) "version"
# 4) "1.0"
# 5) "env"
# 6) "production"

QUIT
```

### 4.2 — Destroy and recreate

```bash
# Destroy everything
docker compose down

# Recreate
docker compose up -d

# Verify Redis persistence
docker exec lab04-redis redis-cli KEYS "*"
# 1) "student:1"   ← PERSISTED! 🎉
# 2) "student:2"
# 3) "student:3"
# 4) "config:app"

docker exec lab04-redis redis-cli GET student:1
# "Maria Silva" ✅
```

> 💡 **Why did Redis persist?** Because we configured `command: redis-server --appendonly yes` (enables AOF persistence) and mounted the volume `redis-data:/data`.

---

## 🔬 Exercise 5: Inspect Volumes

```bash
# View PostgreSQL volume details
docker volume inspect lab04-pgdata

# Output (summarized):
# [
#   {
#     "Name": "lab04-pgdata",
#     "Driver": "local",
#     "Mountpoint": "/var/lib/docker/volumes/lab04-pgdata/_data",
#     "CreatedAt": "2026-05-31T10:00:00Z",
#     "Labels": {"com.docker.compose.project": "lab-04-volumes-and-networks"}
#   }
# ]

# View disk usage of volumes
docker system df -v | head -20
```

---

## 🔬 Exercise 6: Network Isolation Test

Let's prove that containers on different networks **cannot communicate**:

```bash
# Create a container OUTSIDE the lab04-backend network
docker run -d --name outsider alpine:3.20 sleep infinity

# Try to ping PostgreSQL from the "outsider" container
docker exec outsider ping -c 1 lab04-postgres
# ❌ "ping: bad address 'lab04-postgres'"

# Clean up
docker rm -f outsider
```

> ✅ **Conclusion:** Containers outside the `lab04-backend` network cannot access the services. Isolation works!

---

## 🧹 Cleanup

```bash
# Stop everything (keeps volumes)
docker compose down

# If you also want to remove volumes (data lost!):
# docker compose down -v
```

---

## ✅ What we learned

| Concept | Detail |
|---|---|
| Named volumes | Data persists between `docker compose down` / `up` |
| `docker compose down` | Removes containers, keeps volumes |
| `docker compose down -v` | Removes containers **AND** volumes (⚠️ data lost) |
| Internal DNS | Containers find each other by service name |
| Custom network | Isolation between projects/containers |
| `docker volume inspect` | View volume path and metadata |
| `docker network inspect` | View connected containers and IPs |
| Redis AOF | `--appendonly yes` + volume = Redis persistence |

---

**← Previous:** [Lab 03 — Compose Fullstack](../lab-03-compose-fullstack/README.md) | **Start:** [Main README](../../README.md)

# 📖 05 — Docker Networks

> **Objective:** Understand how containers communicate with each other and with the outside world using Docker networks and internal DNS.

---

## 🤔 The Problem: How Do Containers Find Each Other?

Imagine you have two containers: a Python API and a PostgreSQL database. The API needs to connect to the database, but **each container has its own IP**, which changes every time it is recreated.

```python
# ❌ This doesn't work — the IP changes on every docker run!
engine = create_engine("postgresql://postgres:secret@172.17.0.3:5432/mydb")
```

The solution is **Docker networks**: when containers are on the same named network, they find each other **by name** via internal DNS.

```python
# ✅ Using the container/service name — always works!
engine = create_engine("postgresql://postgres:secret@postgres:5432/mydb")
#                                                      ^^^^^^^^
#                                            Service name = DNS hostname
```

---

## 🌐 Types of Docker Networks

Docker offers different network drivers, each for a specific scenario:

### Overview

```
┌──────────────────────────────────────────────────────────────────┐
│                          Host                                    │
│                                                                  │
│  ┌─── bridge (default) ──────────────────────────────────────┐  │
│  │  ┌──────────┐    ┌──────────┐    ┌──────────┐            │  │
│  │  │ Container│    │ Container│    │ Container│            │  │
│  │  │   App    │◄──►│  DB      │◄──►│  Cache   │            │  │
│  │  │ 172.18.  │    │ 172.18.  │    │ 172.18.  │            │  │
│  │  │  0.2     │    │  0.3     │    │  0.4     │            │  │
│  │  └──────────┘    └──────────┘    └──────────┘            │  │
│  │                 Internal Network (isolated)               │  │
│  │            DNS: containers see each other by name         │  │
│  └──────────────────────────────────────────────────────────┘  │
│                           │ -p 8080:80                          │
│                           ▼                                      │
│                    Port 8080 accessible                          │
│                    externally                                    │
└──────────────────────────────────────────────────────────────────┘
```

### Driver Comparison

| Driver | Description | Containers see each other? | External access? | When to use? |
|---|---|---|---|---|
| **bridge** | Private virtual network on the host | ✅ By name (DNS) | Yes, via `-p` | 95% of cases (default) |
| **host** | Container uses host network directly | N/A | Yes, no `-p` | Maximum performance |
| **none** | No network — isolated container | ❌ | ❌ | Maximum security |
| **overlay** | Distributed network across hosts | ✅ | Yes | Docker Swarm / clusters |

---

## 🔹 Bridge Network (Default)

Every Docker installation creates a default bridge network called `bridge`. **However**, it has a limitation: containers on the default network **do not find each other by name** (only by IP).

### Default Bridge vs Named Bridge

```bash
# ── DEFAULT bridge (without --network) ──
docker run -d --name app1 nginx:latest
docker run -d --name app2 nginx:latest

# Trying to ping app1 from app2:
docker exec app2 ping app1
# ❌ "ping: app1: Name or service not known"
# On the default network, DNS by name does NOT work!

# ── NAMED bridge (recommended) ──
docker network create my-network
docker run -d --name app3 --network my-network nginx:latest
docker run -d --name app4 --network my-network nginx:latest

# Now it works!
docker exec app4 ping app3
# ✅ "PING app3 (172.20.0.2): 56 data bytes"
```

> 💡 **Rule:** Always create **named** networks. Never depend on the default bridge network.

---

## 🛠️ Creating Networks and Connecting Containers

### Complete Flow: API + Database on the Same Network

```bash
# 1. Create the network
docker network create project-network

# 2. Start PostgreSQL on the network
docker run -d \
  --name postgres \
  --network project-network \
  -e POSTGRES_PASSWORD=secret \
  -e POSTGRES_DB=mydb \
  postgres:16

# 3. Start the API on the same network
docker run -d \
  --name api \
  --network project-network \
  -e DATABASE_HOST=postgres \
  -e DATABASE_PORT=5432 \
  -p 8000:8000 \
  my-api:1.0

# 4. The API connects to the database using "postgres" as hostname
# Internally: postgresql://postgres:secret@postgres:5432/mydb
#                                              ^^^^^^^^
#                                    Container name = automatic DNS
```

### Network Flow Diagram

```
  Internet / Browser
         │
         │ http://localhost:8000
         │
  ═══════╪════════════════════════════════════
         │        HOST (your machine)
         │
         │ -p 8000:8000
         ▼
  ┌──────────── project-network ─────────────┐
  │                                           │
  │  ┌──────────┐      ┌──────────────┐      │
  │  │   API    │      │  PostgreSQL  │      │
  │  │  :8000   │─────►│    :5432     │      │
  │  │          │ DNS  │              │      │
  │  │ "api"    │      │ "postgres"   │      │
  │  └──────────┘      └──────────────┘      │
  │                                           │
  │   Internal DNS: containers find each      │
  │   other by --name                         │
  └───────────────────────────────────────────┘
```

**Key points:**
- The **API** is accessible externally via `-p 8000:8000`
- **PostgreSQL** **does not have `-p`** — only accessible by containers on the same network
- Containers find each other by **name** (Docker internal DNS)

---

## 🔸 Host Network

The container uses the host network directly — no isolation, no port mapping.

```bash
# Nginx listens directly on host port 80
docker run -d --name nginx-host --network host nginx:latest

# Access: http://localhost:80 (no -p needed!)
```

**When to use:**
- Applications that need **maximum network performance** (no NAT overhead)
- Applications that need to listen on **many ports** (without mapping each one)

**Disadvantages:**
- ❌ No network isolation
- ❌ Port conflicts with the host
- ❌ Doesn't work on Docker Desktop (macOS/Windows) — only native Linux

---

## 🔒 None Network (Full Isolation)

The container has no network interface at all.

```bash
docker run -d --name isolated --network none alpine:3.20 sleep infinity

# No network!
docker exec isolated ping google.com
# ❌ "ping: bad address 'google.com'"
```

**When to use:** Processing sensitive data that should not have network access.

---

## 🌍 Isolation Between Projects

A major advantage of Docker networks is **isolation between projects**. Containers on different networks **cannot see each other**:

```bash
# Project A (e-commerce)
docker network create ecommerce-network
docker run -d --name pg-ecommerce --network ecommerce-network postgres:16
docker run -d --name api-ecommerce --network ecommerce-network api-store:1.0

# Project B (analytics)
docker network create analytics-network
docker run -d --name pg-analytics --network analytics-network postgres:16
docker run -d --name jupyter --network analytics-network jupyter/minimal-notebook

# api-ecommerce CANNOT access pg-analytics (different networks ✅)
# jupyter CANNOT access pg-ecommerce (isolation ✅)
```

### Container on Multiple Networks

A container can be on **more than one network** simultaneously:

```bash
# The monitoring service needs to see all projects
docker network connect ecommerce-network monitoring
docker network connect analytics-network monitoring
```

---

## 🔧 Network Commands

```bash
# ── List all networks ──
docker network ls

# Expected output:
# NETWORK ID     NAME              DRIVER    SCOPE
# a1b2c3d4e5f6   bridge            bridge    local    ← default network
# f6g7h8i9j0k1   host              host      local    ← host network
# l2m3n4o5p6q7   none              null      local    ← no network
# r8s9t0u1v2w3   project-network   bridge    local    ← created by you

# ── Inspect a network ──
docker network inspect project-network

# Shows:
# - Connected containers and their IPs
# - Subnet and gateway
# - Driver and configuration

# ── Connect existing container to a network ──
docker network connect project-network another-service

# ── Disconnect ──
docker network disconnect project-network another-service

# ── Remove a network (no connected containers) ──
docker network rm project-network

# ── Remove all unused networks ──
docker network prune
```

---

## 🐙 Networks in Docker Compose

Compose dramatically simplifies network management:

```yaml
services:
  api:
    build: .
    ports:
      - "8000:8000"
    networks:
      - backend

  postgres:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: secret
    networks:
      - backend

  nginx:
    image: nginx:latest
    ports:
      - "80:80"
    networks:
      - frontend
      - backend   # Nginx connects to both networks

networks:
  frontend:       # Network for external traffic
  backend:        # Internal network for API ↔ Database
```

> 💡 **Compose default network:** If you **don't declare** any network, Compose automatically creates a `<project-name>_default` network and connects all services to it. In most cases, this is sufficient — only declare explicit networks if you need isolation between service groups.

---

## 📝 Summary

| Concept | Description |
|---|---|
| **bridge (named)** | Private network with internal DNS — use for 95% of cases |
| **host** | No isolation — maximum performance (Linux only) |
| **none** | No network — full isolation |
| **Internal DNS** | Containers on the same network find each other by `--name` |
| **Isolation** | Different networks cannot communicate |
| **Compose** | Creates `default` network automatically for all services |

---

**← Previous:** [04 — Volumes and Persistence](04-volumes-and-persistence.md) | **Next:** [06 — Docker Compose](06-docker-compose.md) →

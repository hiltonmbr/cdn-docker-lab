# 🐳 Docker Lab

### **Complete practical tutorial on Docker and Docker Compose**
From zero to multi-container deploy — with functional examples you can run right now.

![Docker](https://img.shields.io/badge/Docker-27.x-2496ED?logo=docker&logoColor=white)
![Docker Compose](https://img.shields.io/badge/Compose-v2-2496ED?logo=docker&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 🎯 What is this repository?

A **hands-on lab** for learning Docker and Docker Compose in practice. Each concept is taught with:

- 📖 **Rich documentation** — detailed explanations with diagrams and analogies
- 🧪 **Practical labs** — step-by-step exercises you run in the terminal
- 💻 **Functional code** — real Python applications that run in containers

> **Target audience:** Students and professionals who want to master Docker from scratch. No prior container experience required.

---

## ⚡ Quick Start (3 minutes)

If you already have Docker installed, you can start right away:

```bash
# 1. Clone the repository
git clone https://github.com/your-username/cdn-docker-lab.git
cd cdn-docker-lab

# 2. Run your first container (Nginx)
docker run -d --name hello -p 8080:80 nginx:latest

# 3. Open in your browser
open http://localhost:8080   # macOS
# or: xdg-open http://localhost:8080  # Linux

# 4. Cleanup
docker rm -f hello
```

**Congratulations!** 🎉 You just started a professional web server with a single command.

---

## ⚙️ Prerequisites

| Requirement | Details |
|---|---|
| **Docker** | [Install Docker Desktop](https://docs.docker.com/get-docker/) (Windows/macOS) or Docker Engine (Linux) |
| **Terminal** | PowerShell (Windows), Terminal.app (macOS), or bash (Linux) |
| **RAM** | 4 GB free (8 GB recommended for Labs 03-04) |
| **Disk** | 5 GB free for Docker images |

Verify your installation:
```bash
docker version        # Docker Engine
docker compose version  # Docker Compose v2
```

---

## 🗺️ Learning Map

The content is organized into **conceptual documentation** + **practical labs**, following a didactic progression:

### 📖 Documentation

| # | Module | Topics | Link |
|---|---|---|---|
| 01 | **Fundamentals** | Docker vs VMs, Image vs Container, Layers, Docker Hub | [📖 Read](docs/01-fundamentals.md) |
| 02 | **Essential Commands** | Complete cheatsheet: images, build, containers, volumes, networks | [📖 Read](docs/02-essential-commands.md) |
| 03 | **Dockerfile & .dockerignore** | Instructions, multi-stage build, best practices, anti-patterns | [📖 Read](docs/03-dockerfile-guide.md) |
| 04 | **Volumes and Persistence** | Ephemeral data, named volume, bind mount, management | [📖 Read](docs/04-volumes-and-persistence.md) |
| 05 | **Networks** | Bridge, host, none, internal DNS, project isolation | [📖 Read](docs/05-networks.md) |
| 06 | **Docker Compose** | YAML anatomy, commands, depends_on, healthcheck, profiles | [📖 Read](docs/06-docker-compose.md) |

### 🧪 Practical Labs

| # | Lab | Approach | What it does | Time | Link |
|---|---|---|---|---|---|
| 01 | **Hello Docker** | **(a)** Ready-made images | Nginx, Redis, PostgreSQL, Ubuntu — no modification | 30 min | [🧪 Go](labs/lab-01-hello-docker/README.md) |
| 02 | **Python API** | **(b)** Compiled image | Dockerfile, build, .dockerignore, healthcheck | 25 min | [🧪 Go](labs/lab-02-python-api/README.md) |
| 03 | **Compose Fullstack** | **(a+b)** Multi-service | API + PostgreSQL + pgAdmin with Docker Compose | 30 min | [🧪 Go](labs/lab-03-compose-fullstack/README.md) |
| 04 | **Volumes & Networks** | Persistence + Network | Test persistence, internal DNS, isolation | 25 min | [🧪 Go](labs/lab-04-volumes-and-networks/README.md) |

### 📍 Suggested Progression

```mermaid
flowchart LR
    A["📖 01 Fundamentals"] --> B["📖 02 Commands"]
    B --> C["🧪 Lab 01 (Ready Images)"]
    D["📖 03 Dockerfile"] --> C
    D --> E["🧪 Lab 02 (Python API)"]
    E --> F["📖 06 Compose"]
    G["📖 04 Volumes"] --> F
    H["📖 05 Networks"] --> F
    F --> I["🧪 Lab 03 (Fullstack)"]
    I --> J["🧪 Lab 04 (Volumes & Networks)"]
```

---

## 📂 Repository Structure

```
cdn-docker-lab/
│
├── 📖 docs/                            # Conceptual documentation
│   ├── 01-fundamentals.md              # Docker vs VMs, Image vs Container
│   ├── 02-essential-commands.md        # Docker command cheatsheet
│   ├── 03-dockerfile-guide.md          # Dockerfile + .dockerignore
│   ├── 04-volumes-and-persistence.md   # Named volumes and bind mounts
│   ├── 05-networks.md                  # Docker networks and internal DNS
│   └── 06-docker-compose.md           # Compose: YAML, commands, patterns
│
├── 🧪 labs/                            # Practical exercises
│   ├── lab-01-hello-docker/            # (a) Ready-made images from Hub
│   │   └── README.md
│   ├── lab-02-python-api/              # (b) Compiled image
│   │   ├── app.py
│   │   ├── requirements.txt
│   │   ├── Dockerfile
│   │   ├── .dockerignore
│   │   └── README.md
│   ├── lab-03-compose-fullstack/       # Multi-service with Compose
│   │   ├── api/
│   │   │   ├── app.py
│   │   │   ├── requirements.txt
│   │   │   └── Dockerfile
│   │   ├── docker-compose.yml
│   │   └── README.md
│   └── lab-04-volumes-and-networks/    # Persistence + Networks
│       ├── docker-compose.yml
│       └── README.md
│
├── 📋 Dockerfile                       # Reference model (multi-stage)
├── 📋 docker-compose.yml               # Reference model (all patterns)
├── 📋 .dockerignore                    # Commented example
├── 📋 .gitignore
├── 📋 CONTRIBUTING.md                  # Contribution guide
└── 📋 README.md                        # ← You are here
```

---

## 🔑 Key Concepts

| Concept | Description |
| :--- | :--- |
| **🖼️ Image** | Immutable, read-only template. Contains everything to run an application: OS, runtime, libs, and code. Created by `docker build` from a `Dockerfile`. |
| **📦 Container** | Running instance of an image. Ephemeral by nature — can be created, stopped, and destroyed at any time. Created by `docker run`. |
| **📄 Dockerfile** | Text file with instructions to build an image. Each instruction (`FROM`, `COPY`, `RUN`) creates a layer in the filesystem. |
| **🚫 .dockerignore** | Excludes files from the build context (like `.git`, `node_modules`, `.env`). Similar to `.gitignore`. |
| **💾 Volume** | Persistence mechanism that survives container destruction. **Named volume** for production and **Bind mount** for development. |
| **🌐 Network** | Allows isolated communication between containers via internal DNS. Containers on the same network find each other **by name** (no need to know IPs). |
| **🐙 Docker Compose** | Orchestrates multiple containers with a single YAML file. Defines services, networks, volumes, and dependencies. One command to start everything: `docker compose up -d`. |

---

## 📝 Quick Cheatsheet

```bash
# ── Containers ──
docker run -d --name app -p 8000:8000 image:tag   # Create and run
docker ps                                           # List running
docker ps -a                                        # List all
docker logs -f app                                  # View logs (real-time)
docker exec -it app bash                            # Enter container
docker stop app                                     # Stop
docker rm -f app                                    # Remove

# ── Images ──
docker build -t name:tag .                          # Build
docker images                                       # List
docker rmi name:tag                                 # Remove

# ── Volumes ──
docker volume ls                                    # List
docker volume inspect name                          # Details
docker volume prune                                 # ⚠️ Remove unused

# ── Networks ──
docker network create my-network                    # Create
docker network ls                                   # List
docker network inspect my-network                   # Details

# ── Compose ──
docker compose up -d                                # Start everything
docker compose up -d --build                        # Start + rebuild
docker compose down                                 # Stop (keeps volumes)
docker compose down -v                              # ⚠️ Stop + remove volumes
docker compose logs -f [service]                    # Logs
docker compose exec service bash                    # Enter service

# ── Cleanup ──
docker system df                                    # Disk usage
docker system prune -a                              # ⚠️ Clean everything unused
```

---

## 📚 References

- [Docker Documentation — Getting Started](https://docs.docker.com/get-started/)
- [Dockerfile Reference](https://docs.docker.com/reference/dockerfile/)
- [Docker Compose File Reference](https://docs.docker.com/compose/compose-file/)
- [Docker Hub — Official Images](https://hub.docker.com/search?image_filter=official)
- Kane, S. P.; Matthias, K. **Docker: Up & Running**. 3rd ed. O'Reilly Media, 2023.

---

## 📄 License

This material is for educational use. Created for the **Data Science for Business** course — UFPB.

---

> **🐳 Containers are the new standard. Master Docker and master modern deployment.**

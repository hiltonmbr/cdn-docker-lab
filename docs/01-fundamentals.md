# 📖 01 — Docker Fundamentals

> **Objective:** Understand the essential concepts before touching the terminal. By the end of this reading, you will be able to differentiate images from containers, understand the layer system, and learn about Docker Hub.

---

## 🤔 Why Docker?

Imagine you developed a Python application on your notebook. Everything works perfectly. Then you send the code to a colleague and...

```
ModuleNotFoundError: No module named 'pandas'
```

Or worse: it works on your colleague's notebook, but breaks on the production server because the Python version is different.

This is the classic **"It works on my machine"** problem 🤷‍♂️

### The Solution: Containers

Docker solves this by packaging your application **along with all its dependencies** (minimal operating system, runtime, libraries) into a portable unit called a **container**.

| | Without Docker | With Docker |
|---|---|---|
| **Dependencies** | Manually installed on each machine | Declared in `Dockerfile`, installed automatically |
| **Reproducibility** | "It works on my machine" | Works on **any** machine |
| **Isolation** | Library version conflicts | Each container is a separate world |
| **Deploy** | Manual, error-prone | One command: `docker run` |

---

## 🐳 Docker vs Virtual Machines

If you have used VirtualBox or Proxmox, you know VMs also solve the isolation problem. But there is a crucial difference:

```
┌─────────────────────────────────────────────────────┐
│              Virtual Machines (VMs)                 │
│                                                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐          │
│  │  App A   │  │  App B   │  │  App C   │          │
│  │  Libs    │  │  Libs    │  │  Libs    │          │
│  │ Guest OS │  │ Guest OS │  │ Guest OS │  ← Each  │
│  │ (Ubuntu) │  │ (Debian) │  │ (Alpine) │    VM has│
│  └──────────┘  └──────────┘  └──────────┘    its   │
│  ┌──────────────────────────────────────┐    own OS │
│  │          Hypervisor (VMM)            │          │
│  └──────────────────────────────────────┘          │
│  ┌──────────────────────────────────────┐          │
│  │       Host Operating System          │          │
│  └──────────────────────────────────────┘          │
│  ┌──────────────────────────────────────┐          │
│  │           Physical Hardware          │          │
│  └──────────────────────────────────────┘          │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│                  Docker Containers                  │
│                                                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐          │
│  │  App A   │  │  App B   │  │  App C   │          │
│  │  Libs    │  │  Libs    │  │  Libs    │          │
│  └──────────┘  └──────────┘  └──────────┘  ← No    │
│  ┌──────────────────────────────────────┐    guest  │
│  │          Docker Engine               │    OS!    │
│  └──────────────────────────────────────┘          │
│  ┌──────────────────────────────────────┐          │
│  │   Host Operating System (shared      │ ← Shared │
│  │        kernel)                       │  kernel  │
│  └──────────────────────────────────────┘          │
│  ┌──────────────────────────────────────┐          │
│  │           Physical Hardware          │          │
│  └──────────────────────────────────────┘          │
└─────────────────────────────────────────────────────┘
```

| Aspect | VM | Container |
|---|---|---|
| **Startup** | Minutes | Milliseconds |
| **Size** | GBs (full OS) | MBs (only what's needed) |
| **Isolation** | Full (own kernel) | Process (shared kernel) |
| **Overhead** | High (CPU, RAM, disk) | Minimal |
| **Density** | ~10 VMs per server | ~100+ containers per server |

> 💡 **Rule of thumb:** Use VMs when you need different OSs (Windows + Linux) or full isolation. Use containers for homogeneous applications that need to scale.

---

## 🖼️ Image vs Container

These are the two most important concepts in Docker. The most useful analogy:

> **Image** = Cake recipe (immutable template)
> **Container** = Baked cake (running instance)

Or, if you code:

> **Image** = Class
> **Container** = Object (class instance)

### Docker Image

An **image** is a **read-only** package that contains:
- A base filesystem (e.g., minimal Ubuntu, Alpine Linux)
- The language runtime (e.g., Python 3.12)
- Application dependencies (e.g., Flask, pandas)
- Application code
- Configuration and startup command

**Characteristics:**
- ✅ **Immutable** — once created, never changes
- ✅ **Versioned** — identified by `name:tag` (e.g., `python:3.12-slim`)
- ✅ **Portable** — works the same on any machine with Docker
- ✅ **Shareable** — can be published to Docker Hub

### Docker Container

A **container** is a running instance of an image. When you run `docker run`, Docker:

1. Takes the image (downloads from Hub if needed)
2. Creates a **writable layer** on top of the image (copy-on-write)
3. Configures network, volumes, and environment variables
4. Executes the command defined in the image (`CMD` or `ENTRYPOINT`)

**Characteristics:**
- 🔄 **Ephemeral** — can be created, stopped, restarted, and destroyed
- ✏️ **Writable layer** — changes made inside the container are temporary
- 🔢 **Multiple instances** — one image can spawn dozens of simultaneous containers

```
              Image: python:3.12-slim
              ┌────────────────────────┐
              │   python + pip + libs  │  (read-only)
              └──────────┬─────────────┘
                         │
           ┌──────────────┼──────────────┐
           │              │              │
           ▼              ▼              ▼
     ┌──────────┐   ┌──────────┐   ┌──────────┐
     │Container │   │Container │   │Container │
     │    #1    │   │    #2    │   │    #3    │
     │(web app) │   │(worker)  │   │(testing) │
     └──────────┘   └──────────┘   └──────────┘
     R/W Layer      R/W Layer      R/W Layer
```

---

## 📚 The Layer System

Docker images are built in **stacked layers**. Each instruction in the `Dockerfile` creates a new layer:

```dockerfile
FROM python:3.12-slim     # Layer 1: OS + Python (~120 MB)
COPY requirements.txt .   # Layer 2: dependencies file (~1 KB)
RUN pip install -r ...    # Layer 3: installed libraries (~50 MB)
COPY . .                  # Layer 4: application code (~500 KB)
```

```
┌─────────────────────────────┐
│  Layer 4: Code (COPY .)     │  ← Changes frequently
├─────────────────────────────┤
│  Layer 3: pip install       │  ← Changes when deps change
├─────────────────────────────┤
│  Layer 2: requirements.txt  │  ← Changes rarely
├─────────────────────────────┤
│  Layer 1: python:3.12-slim │  ← Almost never changes
└─────────────────────────────┘
```

### Why does this matter?

1. **Smart cache:** Docker reuses layers that haven't changed. If you only changed the code (`COPY . .`), the dependency layers are reused — the build is instantaneous.

2. **Sharing:** If 10 images use `python:3.12-slim` as base, that layer exists **only once** on disk.

3. **Efficient size:** When running `docker pull`, only layers you don't already have are downloaded.

> ⚠️ **Performance tip:** Always copy files that change **less** first (e.g., `requirements.txt`) and files that change **more** last (e.g., source code). This maximizes cache efficiency.

---

## 🏪 Docker Hub and Registries

**Docker Hub** ([hub.docker.com](https://hub.docker.com)) is the "GitHub of Docker images" — a public registry where anyone can publish and download images.

### Official Images

Docker Hub maintains **official** images (curated and maintained by Docker Inc. or the software authors):

| Image | Description | Usage example |
|---|---|---|
| `python` | Python runtime | `docker run python:3.12-slim python -c "print('Hello')"` |
| `node` | Node.js runtime | `docker run node:20-alpine node -e "console.log('Hi')"` |
| `postgres` | PostgreSQL database | `docker run -e POSTGRES_PASSWORD=x postgres:16` |
| `nginx` | Web server / reverse proxy | `docker run -p 8080:80 nginx:latest` |
| `redis` | Cache / message broker | `docker run redis:7-alpine` |
| `ubuntu` | Base operating system | `docker run -it ubuntu:24.04 bash` |
| `alpine` | Ultra-light Linux (~5MB) | `docker run alpine:3.20 cat /etc/os-release` |

### Tags (Versions)

Each image has **tags** that identify specific versions:

```
python:3.12          # Python 3.12, full image (~900 MB)
python:3.12-slim     # Python 3.12, no extras (~150 MB) ✅ Recommended
python:3.12-alpine   # Python 3.12, Alpine Linux (~50 MB, may have incompatibilities)
python:latest        # Latest version — ⚠️ avoid in production!
```

> 💡 **Recommendation:** Always use `slim` tags for Python and `alpine` for Node.js and CLI tools. Avoid `latest` — it is a "floating" tag that changes without warning and can break your environment.

### Full Image Names

The full name follows this format:

```
[registry/][namespace/]name:tag

Examples:
  nginx:latest                    → Docker Hub, official namespace, latest tag
  python:3.12-slim                → Docker Hub, official namespace, 3.12-slim tag
  myuser/my-api:1.0               → Docker Hub, personal namespace
  ghcr.io/org/app:v2.1            → GitHub Container Registry
  registry.example.com/api:prod   → Private registry
```

---

## 📝 Summary

| Concept | Definition |
|---|---|
| **Docker** | Platform for creating, distributing, and running containers |
| **Image** | Immutable, read-only template (the "recipe") |
| **Container** | Running instance of an image (the "baked cake") |
| **Layer** | Each Dockerfile instruction generates a layer in the image |
| **Docker Hub** | Public image registry (like GitHub for code) |
| **Tag** | Label that identifies a specific version of an image |

---

**Next:** [02 — Essential Commands](02-essential-commands.md) →

# 🧪 Lab 01 — Hello Docker: Ready-made Images from Hub

> **Objective:** Use official Docker Hub images **without any modifications** — just download and run. You will learn the fundamental container lifecycle commands.

> **Prerequisite:** Docker installed. Verify with `docker version`.

> **Estimated time:** 30 minutes

---

## 📋 What you will practice

- [x] Run containers from official images
- [x] Map ports to access services in the browser
- [x] Inspect logs and run commands inside containers
- [x] Understand the lifecycle: run → stop → start → rm

---

## 🔬 Exercise 1: Nginx — Your First Web Server

**Nginx** is a web server used by 34% of websites on the internet. Let's run it in a container.

### Step 1 — Run Nginx

```bash
docker run -d --name my-nginx -p 8080:80 nginx:latest
```

**What each flag does:**

| Flag | Meaning |
|---|---|
| `-d` | Runs in background (doesn't lock the terminal) |
| `--name my-nginx` | Friendly name for the container |
| `-p 8080:80` | Port 8080 on your computer → port 80 in the container |
| `nginx:latest` | Official Nginx image |

### Step 2 — Verify

```bash
# View running containers
docker ps
```

Expected output:
```
CONTAINER ID   IMAGE          STATUS         PORTS                  NAMES
a1b2c3d4e5f6   nginx:latest   Up 5 seconds   0.0.0.0:8080->80/tcp   my-nginx
```

### Step 3 — Access in browser

Open: **http://localhost:8080**

You will see the default Nginx page: **"Welcome to nginx!"** 🎉

### Step 4 — Explore

```bash
# View server logs
docker logs my-nginx

# View logs in real-time (Ctrl+C to exit)
docker logs -f my-nginx

# Enter the container
docker exec -it my-nginx bash

# Inside the container, view the served HTML page:
cat /usr/share/nginx/html/index.html

# Exit the container
exit
```

### Step 5 — Lifecycle

```bash
# Stop the container
docker stop my-nginx

# Verify: http://localhost:8080 now shows a connection error

# Start again
docker start my-nginx

# http://localhost:8080 is working again!

# Clean up: stop and remove
docker rm -f my-nginx
```

> 💡 **Reflection:** You just started a professional web server with ONE command. No Nginx installation, no configuration. That's the power of Docker.

---

## 🔬 Exercise 2: Redis — In-Memory Cache

**Redis** is an in-memory database used as a cache and message broker. Let's interact with it via the terminal.

### Step 1 — Start Redis

```bash
docker run -d --name my-redis -p 6379:6379 redis:7-alpine
```

> 💡 Note that we used `redis:7-alpine` — the Alpine variant is much smaller (~30 MB vs ~130 MB).

### Step 2 — Interact via CLI

```bash
# Open the Redis client inside the container
docker exec -it my-redis redis-cli
```

### Step 3 — Play with Redis

Inside `redis-cli`:

```redis
# Store a value
SET name "Docker Lab"
# → OK

# Retrieve the value
GET name
# → "Docker Lab"

# Store with expiration (10 seconds)
SET temp "I will disappear!" EX 10
GET temp
# → "I will disappear!"

# Wait 10 seconds...
GET temp
# → (nil) — expired!

# View all keys
KEYS *
# → 1) "name"

# Exit redis-cli
QUIT
```

### Step 4 — Clean up

```bash
docker rm -f my-redis
```

> 🧪 **Experiment:** Stop the container (`docker stop`), start it again (`docker start`), and check if the Redis data is still there. Then remove it (`docker rm -f`), create a new container, and check again. What happened?

---

## 🔬 Exercise 3: PostgreSQL — Relational Database

**PostgreSQL** is the world's most advanced open-source database. Let's run it and create a table.

### Step 1 — Start PostgreSQL

```bash
docker run -d \
  --name my-postgres \
  -e POSTGRES_PASSWORD=secret \
  -e POSTGRES_DB=school \
  -p 5432:5432 \
  postgres:16
```

**New flags:**

| Flag | Meaning |
|---|---|
| `-e POSTGRES_PASSWORD=secret` | Sets the superuser password |
| `-e POSTGRES_DB=school` | Automatically creates a database with that name |

### Step 2 — Connect to the database

```bash
# Open the psql client inside the container
docker exec -it my-postgres psql -U postgres -d school
```

### Step 3 — Create table and insert data

Inside `psql`:

```sql
-- Create table
CREATE TABLE students (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    grade DECIMAL(4,2)
);

-- Insert data
INSERT INTO students (name, email, grade) VALUES
    ('Maria Silva', 'maria@email.com', 9.5),
    ('João Santos', 'joao@email.com', 8.7),
    ('Ana Oliveira', 'ana@email.com', 10.0);

-- Query
SELECT * FROM students;

-- Expected output:
--  id |     name     |      email       | grade
-- ----+--------------+------------------+-------
--   1 | Maria Silva  | maria@email.com  |  9.50
--   2 | João Santos  | joao@email.com   |  8.70
--   3 | Ana Oliveira | ana@email.com    | 10.00

-- Exit psql
\q
```

### Step 4 — Ephemerality test

```bash
# Remove the container
docker rm -f my-postgres

# Create a new container with the same image
docker run -d \
  --name my-postgres-2 \
  -e POSTGRES_PASSWORD=secret \
  -e POSTGRES_DB=school \
  -p 5432:5432 \
  postgres:16

# Connect and verify
docker exec -it my-postgres-2 psql -U postgres -d school \
  -c "SELECT * FROM students;"
# → ERROR: relation "students" does not exist ❌
```

> ⚠️ **Conclusion:** The data was lost! The old container was destroyed and a new one was created from scratch. In [Lab 04](../lab-04-volumes-and-networks/README.md) we will see how to solve this with **volumes**.

### Clean up

```bash
docker rm -f my-postgres-2
```

---

## 🔬 Exercise 4: Interactive Ubuntu

So far we have run background services (`-d`). Now let's use **interactive** mode (`-it`) to explore a container as if it were a lightweight virtual machine.

### Step 1 — Enter Ubuntu

```bash
docker run -it --name my-ubuntu ubuntu:24.04 bash
```

You are **inside** the container! The prompt changed to something like `root@a1b2c3d4e5f6:/#`.

### Step 2 — Explore and install programs

```bash
# View system information
cat /etc/os-release

# Update and install curl
apt update && apt install -y curl

# Make an HTTP request
curl https://httpbin.org/ip
# → { "origin": "200.xxx.xxx.xxx" }

# Install cowsay (just for fun 🐄)
apt install -y cowsay
/usr/games/cowsay "Docker is awesome!"

# Exit the container
exit
```

### Step 3 — Test container persistence

```bash
# The container stopped on exit. Verify:
docker ps -a | grep my-ubuntu
# → STATUS: Exited

# Start again in interactive mode
docker start -ai my-ubuntu

# Is curl still installed? 🤔
curl --version
# → YES! ✅ Because the container (and its writable layer) were preserved.

exit
```

### Step 4 — Test IMAGE persistence

```bash
# Remove the container
docker rm my-ubuntu

# Create a NEW container with the same image
docker run -it --name my-ubuntu-2 ubuntu:24.04 bash

# Is curl installed?
curl --version
# → NO! ❌ "bash: curl: command not found"
# Because the IMAGE is immutable — curl was installed in the writable layer
# of the old container, which was destroyed.

exit
docker rm my-ubuntu-2
```

> 💡 **Key lesson:** Changes made **inside** a container are temporary. To make them permanent, you need to create a **custom image** with a `Dockerfile` — which is the topic of [Lab 02](../lab-02-python-api/README.md)!

---

## 🧹 Final Cleanup

```bash
# Remove all containers created in this lab
docker rm -f my-nginx my-redis my-postgres my-postgres-2 my-ubuntu my-ubuntu-2 2>/dev/null

# Verify that everything was cleaned
docker ps -a

# (Optional) Remove downloaded images
docker rmi nginx:latest redis:7-alpine postgres:16 ubuntu:24.04
```

---

## ✅ What we learned

| Concept | Command |
|---|---|
| Run container in background | `docker run -d --name X -p host:ctn image` |
| Run interactively | `docker run -it --name X image bash` |
| Environment variables | `-e KEY=value` |
| View containers | `docker ps` / `docker ps -a` |
| View logs | `docker logs [-f] name` |
| Enter container | `docker exec -it name bash` |
| Lifecycle | `stop` → `start` → `rm` |
| Data is ephemeral | `rm` + new container = data lost |

---

**Next:** [Lab 02 — Python API with Dockerfile](../lab-02-python-api/README.md) →

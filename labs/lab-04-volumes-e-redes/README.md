# 🧪 Lab 04 — Volumes e Redes na Prática

> **Objetivo:** Testar de forma concreta a persistência de dados com volumes e a comunicação entre contêineres via redes Docker.

> **Pré-requisito:** Conceitos de [04 — Volumes](../../docs/04-volumes-e-persistencia.md) e [05 — Redes](../../docs/05-redes.md). [Lab 01](../lab-01-hello-docker/README.md) completado.

> **Tempo estimado:** 25 minutos

---

## 📋 O que você vai praticar

- [x] Volumes nomeados com PostgreSQL e Redis
- [x] Testar persistência: destruir contêineres e verificar que dados sobrevivem
- [x] DNS interno: pingar serviços pelo nome
- [x] Inspecionar volumes e redes
- [x] Rede customizada com isolamento

---

## 📁 Estrutura deste Lab

```
lab-04-volumes-e-redes/
├── docker-compose.yml    ← PostgreSQL + Redis + contêiner de diagnóstico
└── README.md             ← Você está aqui
```

### Arquitetura

```
┌───────── Rede: lab04-backend ──────────────────────┐
│                                                     │
│  ┌──────────────┐  ┌───────────┐  ┌─────────────┐ │
│  │  PostgreSQL  │  │   Redis   │  │ Diagnóstico │ │
│  │    :5432     │  │   :6379   │  │  (Alpine)   │ │
│  │              │  │           │  │             │ │
│  └──────┬───────┘  └─────┬─────┘  └─────────────┘ │
│         │                │                          │
│    Volume:          Volume:                         │
│  lab04-pgdata     lab04-redis-data                  │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

## 🔬 Exercício 1: Subir o Ambiente

```bash
# Navegue até o diretório deste lab
cd labs/lab-04-volumes-e-redes

# Subir todos os serviços
docker compose up -d
```

### Verificar

```bash
# Ver serviços em execução
docker compose ps

# Saída esperada:
# NAME                SERVICE       STATUS    PORTS
# lab04-postgres      postgres      running   0.0.0.0:5432->5432/tcp
# lab04-redis         redis         running   0.0.0.0:6379->6379/tcp
# lab04-diagnostico   diagnostico   running

# Ver os volumes criados
docker volume ls | grep lab04

# Saída esperada:
# DRIVER    VOLUME NAME
# local     lab04-pgdata
# local     lab04-redis-data

# Ver a rede criada
docker network ls | grep lab04

# NETWORK ID     NAME            DRIVER    SCOPE
# a1b2c3d4e5f6   lab04-backend   bridge    local
```

---

## 🔬 Exercício 2: Testar DNS e Rede

O contêiner `diagnostico` é um Alpine Linux que serve para testar a rede.

```bash
# Instalar utilitários de rede
docker exec lab04-diagnostico apk add --no-cache curl bind-tools

# Pingar o PostgreSQL pelo NOME (DNS interno)
docker exec lab04-diagnostico ping -c 3 postgres
# PING postgres (172.20.0.2): 56 data bytes
# 64 bytes from 172.20.0.2: seq=0 ttl=64 time=0.123 ms ✅

# Pingar o Redis pelo NOME
docker exec lab04-diagnostico ping -c 3 redis
# PING redis (172.20.0.3): 56 data bytes
# 64 bytes from 172.20.0.3: seq=0 ttl=64 time=0.098 ms ✅

# Resolver o DNS para ver o IP
docker exec lab04-diagnostico nslookup postgres
# Name:      postgres
# Address 1: 172.20.0.2 lab04-postgres.lab04-backend

# Inspecionar a rede para ver todos os contêineres
docker network inspect lab04-backend --format '{{range .Containers}}{{.Name}}: {{.IPv4Address}}{{"\n"}}{{end}}'
# lab04-postgres: 172.20.0.2/16
# lab04-redis: 172.20.0.3/16
# lab04-diagnostico: 172.20.0.4/16
```

> 💡 **Conclusão:** Contêineres na mesma rede se encontram automaticamente pelo nome via DNS interno. Não é preciso saber o IP!

---

## 🔬 Exercício 3: Persistência no PostgreSQL

### 3.1 — Inserir dados

```bash
# Conectar ao PostgreSQL
docker exec -it lab04-postgres psql -U postgres -d lab_volumes

# Dentro do psql:
```

```sql
-- Criar tabela
CREATE TABLE experimento (
    id SERIAL PRIMARY KEY,
    descricao TEXT NOT NULL,
    valor DECIMAL(10,2),
    data_registro TIMESTAMP DEFAULT NOW()
);

-- Inserir dados
INSERT INTO experimento (descricao, valor) VALUES
    ('Medição A', 42.5),
    ('Medição B', 73.2),
    ('Medição C', 15.8);

-- Verificar
SELECT * FROM experimento;

--  id | descricao  | valor |     data_registro
-- ----+------------+-------+------------------------
--   1 | Medição A  | 42.50 | 2026-05-31 12:00:00
--   2 | Medição B  | 73.20 | 2026-05-31 12:00:00
--   3 | Medição C  | 15.80 | 2026-05-31 12:00:00

-- Sair
\q
```

### 3.2 — Destruir e recriar

```bash
# DESTRUIR todos os contêineres (sem -v → volumes preservados)
docker compose down

# Verificar: contêineres removidos, mas volumes existem
docker volume ls | grep lab04
# local     lab04-pgdata       ← AINDA EXISTE! ✅
# local     lab04-redis-data   ← AINDA EXISTE! ✅

# Recriar tudo
docker compose up -d

# Verificar que os dados sobreviveram
docker exec -it lab04-postgres psql -U postgres -d lab_volumes \
  -c "SELECT * FROM experimento;"

#  id | descricao  | valor |     data_registro
# ----+------------+-------+------------------------
#   1 | Medição A  | 42.50 | 2026-05-31 12:00:00  🎉
#   2 | Medição B  | 73.20 | 2026-05-31 12:00:00  🎉
#   3 | Medição C  | 15.80 | 2026-05-31 12:00:00  🎉
```

> ✅ **Conclusão:** Os dados sobreviveram à destruição dos contêineres porque estão no **volume** `lab04-pgdata`, não no contêiner.

---

## 🔬 Exercício 4: Persistência no Redis

### 4.1 — Inserir dados

```bash
# Conectar ao Redis
docker exec -it lab04-redis redis-cli
```

```redis
# Armazenar dados
SET aluno:1 "Maria Silva"
SET aluno:2 "João Santos"
SET aluno:3 "Ana Oliveira"

# Hash (estrutura de dados mais complexa)
HSET config:app nome "Docker Lab" versao "1.0" env "producao"

# Verificar
KEYS *
# 1) "aluno:1"
# 2) "aluno:2"
# 3) "aluno:3"
# 4) "config:app"

GET aluno:1
# "Maria Silva"

HGETALL config:app
# 1) "nome"
# 2) "Docker Lab"
# 3) "versao"
# 4) "1.0"
# 5) "env"
# 6) "producao"

QUIT
```

### 4.2 — Destruir e recriar

```bash
# Destruir tudo
docker compose down

# Recriar
docker compose up -d

# Verificar persistência do Redis
docker exec lab04-redis redis-cli KEYS "*"
# 1) "aluno:1"   ← PERSISTIU! 🎉
# 2) "aluno:2"
# 3) "aluno:3"
# 4) "config:app"

docker exec lab04-redis redis-cli GET aluno:1
# "Maria Silva" ✅
```

> 💡 **Por que o Redis persistiu?** Porque configuramos `command: redis-server --appendonly yes` (ativa persistência AOF) e montamos o volume `redis-data:/data`.

---

## 🔬 Exercício 5: Inspecionar Volumes

```bash
# Ver detalhes do volume do PostgreSQL
docker volume inspect lab04-pgdata

# Saída (resumida):
# [
#   {
#     "Name": "lab04-pgdata",
#     "Driver": "local",
#     "Mountpoint": "/var/lib/docker/volumes/lab04-pgdata/_data",
#     "CreatedAt": "2026-05-31T10:00:00Z",
#     "Labels": {"com.docker.compose.project": "lab-04-volumes-e-redes"}
#   }
# ]

# Ver uso de disco dos volumes
docker system df -v | head -20
```

---

## 🔬 Exercício 6: Teste de Isolamento de Rede

Vamos provar que contêineres em redes diferentes **não se comunicam**:

```bash
# Criar um contêiner FORA da rede lab04-backend
docker run -d --name outsider alpine:3.20 sleep infinity

# Tentar pingar o PostgreSQL do contêiner "outsider"
docker exec outsider ping -c 1 lab04-postgres
# ❌ "ping: bad address 'lab04-postgres'"

# Limpar
docker rm -f outsider
```

> ✅ **Conclusão:** Contêineres fora da rede `lab04-backend` não conseguem acessar os serviços. Isolamento funciona!

---

## 🧹 Limpeza

```bash
# Parar tudo (mantém volumes)
docker compose down

# Se quiser remover TAMBÉM os volumes (dados perdidos!):
# docker compose down -v
```

---

## ✅ O que aprendemos

| Conceito | Detalhe |
|---|---|
| Volumes nomeados | Dados persistem entre `docker compose down` / `up` |
| `docker compose down` | Remove contêineres, mantém volumes |
| `docker compose down -v` | Remove contêineres **E** volumes (⚠️ dados perdidos) |
| DNS interno | Contêineres se encontram pelo nome do serviço |
| Rede customizada | Isolamento entre projetos/contêineres |
| `docker volume inspect` | Ver caminho e metadados do volume |
| `docker network inspect` | Ver contêineres conectados e IPs |
| Redis AOF | `--appendonly yes` + volume = persistência no Redis |

---

**← Anterior:** [Lab 03 — Compose Fullstack](../lab-03-compose-fullstack/README.md) | **Início:** [README Principal](../../README.md)

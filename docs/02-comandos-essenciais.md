# 📖 02 — Comandos Essenciais do Docker

> **Objetivo:** Um guia de referência rápida com os comandos mais usados no dia a dia. Cada comando inclui sintaxe, flags importantes, exemplo prático e a saída esperada.

---

## 🖼️ Comandos de Imagens

Imagens são os templates a partir dos quais contêineres são criados.

### `docker pull` — Baixar uma imagem

Baixa uma imagem do Docker Hub (ou outro registro) para o disco local, sem executá-la.

```bash
# Sintaxe
docker pull <imagem>:<tag>

# Exemplos
docker pull nginx:latest          # Nginx, última versão
docker pull python:3.12-slim      # Python slim (recomendada)
docker pull postgres:16            # PostgreSQL 16
docker pull alpine:3.20            # Linux ultra-leve (~5 MB)
```

**Saída esperada:**
```
3.12-slim: Pulling from library/python
a2abf6c4d29d: Pull complete
286a406eb3e0: Pull complete
Status: Downloaded newer image for python:3.12-slim
```

> 💡 **Nota:** Você não precisa fazer `pull` manualmente. O `docker run` baixa a imagem automaticamente se ela não existir localmente. O `pull` é útil para pré-baixar imagens (ex: antes de uma aula sem internet).

---

### `docker images` — Listar imagens locais

Mostra todas as imagens armazenadas no seu disco.

```bash
# Listar todas as imagens
docker images

# Filtrar por nome
docker images python

# Formato compacto (só IDs)
docker images -q
```

**Saída esperada:**
```
REPOSITORY   TAG          IMAGE ID       CREATED       SIZE
python       3.12-slim    a1b2c3d4e5f6   2 days ago    155MB
nginx        latest       f6g7h8i9j0k1   1 week ago    187MB
postgres     16           l2m3n4o5p6q7   3 days ago    432MB
```

---

### `docker rmi` — Remover uma imagem

Remove uma imagem do disco local. Falha se algum contêiner (mesmo parado) estiver usando-a.

```bash
# Remover por nome:tag
docker rmi python:3.12-slim

# Remover por ID
docker rmi a1b2c3d4e5f6

# Forçar remoção (mesmo com contêineres parados)
docker rmi -f python:3.12-slim

# Remover TODAS as imagens sem uso
docker image prune -a
```

---

### `docker inspect` — Detalhes de uma imagem

Exibe metadados completos em JSON: camadas, variáveis de ambiente, portas expostas, comando padrão, etc.

```bash
docker inspect python:3.12-slim

# Extrair informação específica com Go template
docker inspect --format '{{.Config.Cmd}}' python:3.12-slim
# Saída: [python3]

docker inspect --format '{{.Architecture}}' python:3.12-slim
# Saída: amd64
```

---

### `docker history` — Histórico de camadas

Mostra cada camada da imagem, o comando que a criou e seu tamanho.

```bash
docker history python:3.12-slim
```

**Saída esperada:**
```
IMAGE          CREATED       CREATED BY                                      SIZE
a1b2c3d4e5f6   2 days ago   CMD ["python3"]                                 0B
<missing>      2 days ago   RUN pip install --upgrade pip                    12MB
<missing>      2 days ago   ENV PATH=/usr/local/bin:/usr/local/sbin:...      0B
<missing>      3 days ago   RUN apt-get update && apt-get install ...        45MB
...
```

---

## 🔨 Comandos de Build

### `docker build` — Construir uma imagem

Cria uma imagem a partir de um `Dockerfile`.

```bash
# Sintaxe básica (. = diretório com o Dockerfile)
docker build -t <nome>:<tag> .

# Exemplos
docker build -t minha-api:1.0 .                  # Build com tag
docker build -t minha-api:latest -t minha-api:1.0 .  # Duas tags de uma vez
docker build -f Dockerfile.prod -t api:prod .     # Dockerfile alternativo
docker build --no-cache -t minha-api:1.0 .        # Ignorar cache (rebuild total)
docker build --build-arg VERSION=3.12 -t app .    # Passar argumento de build
```

**Flags importantes:**

| Flag | Função |
|---|---|
| `-t nome:tag` | Nomeia e versiona a imagem |
| `-f arquivo` | Usa um Dockerfile com nome diferente |
| `--no-cache` | Reconstrói todas as camadas (ignora cache) |
| `--build-arg K=V` | Passa variáveis para o build (`ARG` no Dockerfile) |
| `--target stage` | Build até um stage específico (multi-stage) |
| `--platform` | Especifica plataforma (ex: `linux/amd64`) |

---

### `docker tag` — Criar alias para uma imagem

Adiciona um novo nome/tag a uma imagem existente (não cria cópia).

```bash
# Renomear localmente
docker tag minha-api:1.0 minha-api:latest

# Preparar para push em registro privado
docker tag minha-api:1.0 meuuser/minha-api:1.0
```

---

### `docker push` — Enviar para um registro

Publica a imagem no Docker Hub (ou outro registro). Requer `docker login` prévio.

```bash
docker login                                    # Autenticar no Docker Hub
docker push meuuser/minha-api:1.0               # Enviar imagem
```

---

## 📦 Comandos de Contêineres

### `docker run` — Criar e iniciar um contêiner

O comando mais usado do Docker. Cria um contêiner a partir de uma imagem e o inicia.

```bash
# Sintaxe
docker run [opções] <imagem> [comando]

# ── Exemplos Comuns ──

# Rodar em background (daemon) com porta mapeada
docker run -d --name meu-nginx -p 8080:80 nginx:latest

# Rodar interativamente (abre terminal dentro do contêiner)
docker run -it --name meu-ubuntu ubuntu:24.04 bash

# Com variáveis de ambiente
docker run -d --name meu-pg \
  -e POSTGRES_PASSWORD=segredo \
  -e POSTGRES_DB=meubanco \
  postgres:16

# Com volume (persistência de dados)
docker run -d --name meu-pg \
  -v pgdata:/var/lib/postgresql/data \
  -p 5432:5432 \
  postgres:16

# Com bind mount (desenvolvimento — edite no host, execute no contêiner)
docker run -d --name app \
  -v $(pwd)/src:/app/src \
  -p 8000:8000 \
  minha-api:1.0

# Com rede customizada
docker run -d --name app --network minha-rede minha-api:1.0

# Remover contêiner automaticamente ao parar
docker run --rm alpine:3.20 echo "Olá e tchau!"

# Limitar recursos (CPU e memória)
docker run -d --name app \
  --memory=512m --cpus=1.0 \
  minha-api:1.0
```

**Flags essenciais:**

| Flag | Função | Exemplo |
|---|---|---|
| `-d` | Rodar em background (detached) | `-d` |
| `-it` | Modo interativo + terminal | `-it ubuntu bash` |
| `--name` | Nome amigável do contêiner | `--name meu-app` |
| `-p host:contêiner` | Mapear porta | `-p 8080:80` |
| `-e VAR=valor` | Definir variável de ambiente | `-e DB_HOST=postgres` |
| `-v nome:/path` | Montar volume nomeado | `-v pgdata:/var/lib/...` |
| `-v /local:/path` | Bind mount (diretório do host) | `-v $(pwd):/app` |
| `--network` | Conectar a uma rede | `--network minha-rede` |
| `--rm` | Remover contêiner ao parar | `--rm` |
| `--restart` | Política de reinício | `--restart unless-stopped` |
| `--memory` | Limite de memória | `--memory=512m` |
| `--cpus` | Limite de CPU | `--cpus=1.5` |

---

### `docker ps` — Listar contêineres

```bash
# Contêineres em execução
docker ps

# TODOS os contêineres (incluindo parados)
docker ps -a

# Apenas IDs
docker ps -q

# Formato personalizado
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
```

**Saída esperada:**
```
CONTAINER ID   IMAGE          COMMAND                  STATUS          PORTS                  NAMES
a1b2c3d4e5f6   nginx:latest   "/docker-entrypoint.…"   Up 5 minutes   0.0.0.0:8080->80/tcp   meu-nginx
```

---

### `docker logs` — Ver logs de um contêiner

```bash
# Ver todos os logs
docker logs meu-nginx

# Seguir logs em tempo real (como tail -f)
docker logs -f meu-nginx

# Últimas 50 linhas
docker logs --tail 50 meu-nginx

# Com timestamps
docker logs -t meu-nginx

# Combinar: últimas 20 linhas + follow + timestamps
docker logs -f -t --tail 20 meu-nginx
```

---

### `docker exec` — Executar comando dentro de um contêiner

Executa um comando em um contêiner **que já está rodando**.

```bash
# Abrir um terminal bash dentro do contêiner
docker exec -it meu-nginx bash

# Executar um comando pontual
docker exec meu-pg psql -U postgres -d meubanco -c "SELECT 1;"

# Listar arquivos dentro do contêiner
docker exec meu-nginx ls -la /usr/share/nginx/html/

# Verificar variáveis de ambiente
docker exec meu-pg env | grep POSTGRES
```

> 💡 **Dica:** `docker exec` é essencial para debug. Quando algo não funciona, entre no contêiner e investigue!

---

### Ciclo de Vida: `stop`, `start`, `restart`, `rm`

```bash
# Parar um contêiner (envia SIGTERM, aguarda 10s, depois SIGKILL)
docker stop meu-nginx

# Iniciar um contêiner que foi parado
docker start meu-nginx

# Reiniciar
docker restart meu-nginx

# Remover um contêiner parado
docker rm meu-nginx

# Forçar remoção (mesmo rodando)
docker rm -f meu-nginx

# Remover TODOS os contêineres parados
docker container prune
```

**Diagrama do ciclo de vida:**

```
                docker run
    [Imagem] ──────────────► [Rodando]
                                │
                   docker stop  │  docker start
                       ┌────────┼────────┐
                       ▼                 │
                  [Parado] ──────────────┘
                       │
              docker rm│
                       ▼
                  [Removido]
```

---

## 💾 Comandos de Volumes

Volumes persistem dados além do ciclo de vida do contêiner. Detalhes em [04-volumes-e-persistencia.md](04-volumes-e-persistencia.md).

```bash
# ── Criar ──
docker volume create meus-dados

# ── Listar ──
docker volume ls

# ── Inspecionar (ver onde está no disco) ──
docker volume inspect meus-dados

# ── Remover ──
docker volume rm meus-dados

# ── Remover todos os volumes não utilizados ──
docker volume prune

# ── Usar ao criar contêiner ──
docker run -v meus-dados:/app/data minha-api:1.0
```

---

## 🌐 Comandos de Rede

Redes permitem comunicação entre contêineres. Detalhes em [05-redes.md](05-redes.md).

```bash
# ── Criar ──
docker network create minha-rede

# ── Listar ──
docker network ls

# ── Inspecionar (ver contêineres conectados, IPs) ──
docker network inspect minha-rede

# ── Conectar contêiner existente a uma rede ──
docker network connect minha-rede meu-app

# ── Desconectar ──
docker network disconnect minha-rede meu-app

# ── Remover ──
docker network rm minha-rede

# ── Remover todas as redes não utilizadas ──
docker network prune
```

---

## 🧹 Comandos de Limpeza (Sistema)

Com o tempo, imagens antigas, contêineres parados e volumes órfãos acumulam espaço em disco.

```bash
# Ver uso de disco do Docker
docker system df

# Saída esperada:
# TYPE            TOTAL   ACTIVE   SIZE      RECLAIMABLE
# Images          15      3        4.2GB     3.1GB (73%)
# Containers      8       2        125MB     95MB (76%)
# Local Volumes   5       2        1.8GB     800MB (44%)

# Limpeza segura (remove apenas itens sem uso, pede confirmação)
docker system prune

# Limpeza agressiva (remove TUDO sem uso, incluindo imagens)
docker system prune -a

# Limpeza com volumes (remove também volumes órfãos — CUIDADO!)
docker system prune -a --volumes
```

> ⚠️ **Cuidado:** `docker system prune -a --volumes` é irreversível. Dados de bancos de dados em volumes serão perdidos permanentemente!

---

## 📋 Tabela-Resumo

### Imagens
| Comando | Ação |
|---|---|
| `docker pull img:tag` | Baixar imagem |
| `docker images` | Listar imagens locais |
| `docker rmi img:tag` | Remover imagem |
| `docker inspect img` | Metadados (JSON) |
| `docker history img` | Histórico de camadas |
| `docker image prune -a` | Remover imagens sem uso |

### Build
| Comando | Ação |
|---|---|
| `docker build -t nome:tag .` | Construir imagem |
| `docker tag origem destino` | Criar alias/tag |
| `docker push user/img:tag` | Enviar para registro |

### Contêineres
| Comando | Ação |
|---|---|
| `docker run [opts] img` | Criar e iniciar |
| `docker ps` / `docker ps -a` | Listar (ativos / todos) |
| `docker logs [-f] nome` | Ver logs |
| `docker exec -it nome bash` | Terminal interativo |
| `docker stop nome` | Parar |
| `docker start nome` | Iniciar (parado) |
| `docker rm [-f] nome` | Remover |
| `docker container prune` | Remover todos parados |

### Volumes
| Comando | Ação |
|---|---|
| `docker volume create nome` | Criar volume |
| `docker volume ls` | Listar |
| `docker volume inspect nome` | Detalhes |
| `docker volume rm nome` | Remover |
| `docker volume prune` | Remover não utilizados |

### Redes
| Comando | Ação |
|---|---|
| `docker network create nome` | Criar rede |
| `docker network ls` | Listar |
| `docker network inspect nome` | Detalhes |
| `docker network connect rede ctn` | Conectar contêiner |
| `docker network rm nome` | Remover |

### Sistema
| Comando | Ação |
|---|---|
| `docker system df` | Uso de disco |
| `docker system prune [-a]` | Limpeza |
| `docker info` | Informações do Docker Engine |
| `docker version` | Versão do Docker |

---

**← Anterior:** [01 — Fundamentos](01-fundamentos.md) | **Próximo:** [03 — Dockerfile & .dockerignore](03-dockerfile-guia.md) →

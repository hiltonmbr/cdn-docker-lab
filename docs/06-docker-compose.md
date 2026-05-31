# 📖 06 — Docker Compose

> **Objetivo:** Dominar o Docker Compose para orquestrar ambientes multi-contêiner com um único arquivo YAML e um único comando.

---

## 🤯 O Problema: Multi-Contêiner Manual

No mundo real, uma aplicação raramente é um contêiner sozinho. Um projeto típico envolve:

- **PostgreSQL** (banco de dados)
- **Redis** (cache)
- **API Python** (backend)
- **pgAdmin** (gerenciamento do banco)

Para subir tudo manualmente, você precisaria de **quatro comandos `docker run`**, cada um com uma dúzia de flags:

```bash
# 😵 Fazer isso toda vez? Não, obrigado.
docker network create minha-rede

docker run -d --name postgres --network minha-rede \
  -e POSTGRES_PASSWORD=segredo -e POSTGRES_DB=projeto \
  -v pgdata:/var/lib/postgresql/data postgres:16

docker run -d --name redis --network minha-rede redis:7-alpine

docker run -d --name api --network minha-rede \
  -e DATABASE_HOST=postgres -e REDIS_HOST=redis \
  -p 8000:8000 minha-api:1.0

docker run -d --name pgadmin --network minha-rede \
  -e PGADMIN_DEFAULT_EMAIL=admin@lab.com \
  -e PGADMIN_DEFAULT_PASSWORD=admin \
  -p 5050:80 dpage/pgadmin4
```

E para parar tudo? Quatro `docker stop` + quatro `docker rm`. Propenso a erros e impossível de versionar.

---

## 🐙 A Solução: Docker Compose

O **Docker Compose** transforma esses quatro comandos em um único arquivo `docker-compose.yml`:

```yaml
services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: segredo
      POSTGRES_DB: projeto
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

**Um comando para subir tudo:**
```bash
docker compose up -d
```

**Um comando para parar tudo:**
```bash
docker compose down
```

---

## 📄 Anatomia do `docker-compose.yml`

O arquivo é dividido em seções bem definidas:

```yaml
# ╔══════════════════════════════════════════════════════════╗
# ║  docker-compose.yml — Estrutura Completa                ║
# ╚══════════════════════════════════════════════════════════╝

# ── SERVIÇOS ──
# Cada serviço = um contêiner (ou réplicas de um contêiner)
services:

  nome-do-servico:
    # ┌── Origem da Imagem (escolha UMA) ──┐
    image: imagem:tag           # Imagem pronta do Hub
    # OU
    build:                      # Construir a partir de Dockerfile
      context: ./diretorio      # Diretório com o Dockerfile
      dockerfile: Dockerfile    # Nome do arquivo (padrão: Dockerfile)

    # ┌── Configuração ──┐
    ports:                      # Mapeamento de portas
      - "8080:80"               # host:contêiner
    environment:                # Variáveis de ambiente
      CHAVE: valor
    env_file:                   # Carregar variáveis de arquivo
      - .env
    volumes:                    # Montagem de volumes
      - nome-volume:/caminho    # Volume nomeado
      - ./local:/caminho        # Bind mount
    networks:                   # Redes específicas
      - rede-backend

    # ┌── Dependências e Saúde ──┐
    depends_on:                 # Ordem de inicialização
      - outro-servico
    healthcheck:                # Verificação de saúde
      test: ["CMD", "curl", "-f", "http://localhost/health"]
      interval: 30s
      timeout: 5s
      retries: 3
    restart: unless-stopped     # Política de reinício

    # ┌── Recursos ──┐
    deploy:
      resources:
        limits:
          memory: 512M
          cpus: "1.0"

# ── VOLUMES ──
# Declaração dos volumes nomeados usados nos serviços
volumes:
  nome-volume:

# ── REDES ──
# Declaração de redes customizadas (opcional)
networks:
  rede-backend:
```

---

## 🎮 Comandos Essenciais do Compose

Todos os comandos devem ser executados **no diretório** onde está o `docker-compose.yml`.

### Iniciar e Parar

```bash
# Subir todos os serviços em background
docker compose up -d

# Subir E reconstruir imagens (após mudanças no Dockerfile)
docker compose up -d --build

# Subir apenas um serviço específico (e suas dependências)
docker compose up -d api

# Parar todos os serviços (mantém volumes e redes)
docker compose down

# Parar E remover volumes (⚠️ dados perdidos!)
docker compose down -v

# Parar E remover imagens construídas
docker compose down --rmi local
```

### Monitoramento

```bash
# Ver serviços em execução
docker compose ps

# Ver logs de todos os serviços
docker compose logs

# Seguir logs de um serviço específico em tempo real
docker compose logs -f api

# Ver logs com timestamps
docker compose logs -t api

# Últimas 50 linhas de cada serviço
docker compose logs --tail 50
```

### Interação

```bash
# Executar comando dentro de um serviço
docker compose exec postgres psql -U postgres

# Abrir terminal bash
docker compose exec api bash

# Executar comando pontual (cria contêiner temporário)
docker compose run --rm api python manage.py migrate
```

### Gerenciamento

```bash
# Reiniciar um serviço
docker compose restart api

# Parar um serviço sem removê-lo
docker compose stop api

# Iniciar um serviço parado
docker compose start api

# Ver uso de recursos (CPU, memória)
docker compose top

# Validar a sintaxe do docker-compose.yml
docker compose config
```

---

## 🔧 Recursos Avançados

### `depends_on` — Ordem de Inicialização

```yaml
services:
  api:
    build: .
    depends_on:
      - postgres    # Postgres sobe ANTES da API
      - redis       # Redis sobe ANTES da API
  
  postgres:
    image: postgres:16
  
  redis:
    image: redis:7-alpine
```

> ⚠️ **Cuidado:** `depends_on` garante que o contêiner **inicia**, mas não que o serviço está **pronto**. O PostgreSQL pode demorar segundos para aceitar conexões após iniciar. Para isso, use `healthcheck`.

### `depends_on` com `healthcheck` (Recomendado)

```yaml
services:
  api:
    build: .
    depends_on:
      postgres:
        condition: service_healthy   # ← Espera o banco estar PRONTO
      redis:
        condition: service_started   # ← Apenas espera iniciar
  
  postgres:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: segredo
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

### `env_file` — Variáveis de Ambiente em Arquivo

Em vez de colocar senhas diretamente no YAML (que vai para o Git!), use um arquivo `.env`:

```bash
# .env (NÃO versionar — adicione ao .gitignore!)
POSTGRES_PASSWORD=super-segredo-2026
POSTGRES_DB=producao
API_SECRET_KEY=minha-chave-secreta
```

```yaml
# docker-compose.yml
services:
  postgres:
    image: postgres:16
    env_file:
      - .env           # Carrega todas as variáveis do arquivo
  
  api:
    build: .
    env_file:
      - .env
    environment:        # Estas têm prioridade sobre o env_file
      DEBUG: "false"
```

### `restart` — Política de Reinício

```yaml
services:
  api:
    build: .
    restart: unless-stopped    # Reinicia automaticamente, exceto se parado manualmente

# Opções:
#   no              → Nunca reinicia (padrão)
#   always          → Sempre reinicia (inclusive após reboot do host)
#   on-failure      → Reinicia somente se o contêiner sair com erro
#   unless-stopped  → Como "always", mas para se você usar docker stop
```

### `build` com Argumentos

```yaml
services:
  api:
    build:
      context: ./api                # Diretório com o código e Dockerfile
      dockerfile: Dockerfile.prod   # Dockerfile específico
      args:                         # Argumentos de build (ARG no Dockerfile)
        PYTHON_VERSION: "3.12"
        ENV: production
    image: minha-api:prod           # Nome da imagem construída
```

### `profiles` — Serviços Opcionais

```yaml
services:
  api:
    build: .
    ports:
      - "8000:8000"
    # Sem profile → sobe sempre

  postgres:
    image: postgres:16
    # Sem profile → sobe sempre

  pgadmin:
    image: dpage/pgadmin4
    ports:
      - "5050:80"
    profiles:
      - debug            # ← Só sobe se o profile "debug" for ativado

  redis-commander:
    image: rediscommander/redis-commander
    profiles:
      - debug            # ← Só sobe com o profile "debug"
```

```bash
# Subir apenas os serviços sem profile (api + postgres)
docker compose up -d

# Subir TUDO, incluindo os de debug
docker compose --profile debug up -d
```

---

## 🏗️ Compose: Build vs Image

Você pode misturar serviços que usam imagens prontas do Hub com serviços que constroem imagens locais:

```yaml
services:
  # ── Imagem pronta do Hub (sem build) ──
  postgres:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: segredo

  # ── Imagem construída localmente ──
  api:
    build:
      context: ./api
    ports:
      - "8000:8000"
    depends_on:
      - postgres
```

```bash
# Subir (constrói imagens automaticamente no primeiro uso)
docker compose up -d

# Forçar rebuild após mudanças no Dockerfile ou código
docker compose up -d --build

# Apenas construir sem subir
docker compose build

# Rebuild de um serviço específico
docker compose build api
```

---

## 📋 Tabela-Resumo de Comandos Compose

| Comando | Ação |
|---|---|
| `docker compose up -d` | Subir todos os serviços em background |
| `docker compose up -d --build` | Subir com rebuild de imagens |
| `docker compose down` | Parar e remover contêineres (mantém volumes) |
| `docker compose down -v` | Parar e remover tudo (⚠️ inclusive volumes) |
| `docker compose ps` | Listar serviços em execução |
| `docker compose logs -f [svc]` | Ver logs em tempo real |
| `docker compose exec svc cmd` | Executar comando em serviço rodando |
| `docker compose run --rm svc cmd` | Executar comando pontual |
| `docker compose restart [svc]` | Reiniciar serviço |
| `docker compose config` | Validar sintaxe do YAML |
| `docker compose build` | Construir imagens sem subir |
| `docker compose top` | Ver processos em execução |

---

## 🧪 Exercício Rápido

Monte um `docker-compose.yml` para o seguinte cenário:
- Um **PostgreSQL 16** com banco `loja`, senha `loja123`, volume persistente
- Um **pgAdmin** na porta `5050`, com login `admin@lab.com` / `admin`
- O pgAdmin deve depender do PostgreSQL

<details>
<summary>🔍 Ver resposta</summary>

```yaml
services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: loja123
      POSTGRES_DB: loja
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
# Acesse: http://localhost:5050
# Login: admin@lab.com / admin
# Registre o server: host=postgres, port=5432, user=postgres, senha=loja123
```

</details>

---

**← Anterior:** [05 — Redes](05-redes.md) | **Próximo:** [Lab 01 — Hello Docker](../labs/lab-01-hello-docker/README.md) →

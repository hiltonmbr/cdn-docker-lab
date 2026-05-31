# 🧪 Lab 03 — Docker Compose Fullstack

> **Objetivo:** Orquestrar um ambiente completo com múltiplos serviços usando Docker Compose: uma API Python customizada, um banco PostgreSQL e opcionalmente o pgAdmin.

> **Pré-requisito:** [Lab 01](../lab-01-hello-docker/README.md) e [Lab 02](../lab-02-api-python/README.md) completados.

> **Tempo estimado:** 30 minutos

---

## 📋 O que você vai praticar

- [x] Definir múltiplos serviços em um `docker-compose.yml`
- [x] Combinar imagem pronta (PostgreSQL) com imagem customizada (API Python)
- [x] Comunicação entre contêineres via DNS interno
- [x] Persistência de dados com volumes nomeados
- [x] `depends_on` com `healthcheck`
- [x] Profiles para serviços opcionais

---

## 📁 Estrutura deste Lab

```
lab-03-compose-fullstack/
├── api/
│   ├── app.py              ← API FastAPI com CRUD de tarefas
│   ├── requirements.txt    ← Dependências (FastAPI + psycopg2)
│   └── Dockerfile          ← Receita para a imagem da API
├── docker-compose.yml      ← Orquestração dos 3 serviços
└── README.md               ← Você está aqui
```

---

## 🏗️ Arquitetura

```
  Internet / Navegador
         │
         ├── http://localhost:8000 ──────► API Python (FastAPI)
         │                                     │
         │                               DNS: "postgres"
         │                                     │
         │                                     ▼
         │                                PostgreSQL 16
         │                                (volume: pgdata)
         │
         └── http://localhost:5050 ──────► pgAdmin (opcional)
                                               │
                                         DNS: "postgres"
                                               │
                                               ▼
                                          PostgreSQL 16
```

**Pontos-chave:**
- A API se conecta ao PostgreSQL usando `postgres` como hostname (nome do serviço no Compose)
- O PostgreSQL persiste dados em um volume nomeado (`pgdata`)
- O pgAdmin é **opcional** — só sobe com `--profile tools`

---

## 🔬 Passo 1 — Entender o `docker-compose.yml`

Abra o [docker-compose.yml](docker-compose.yml) e note:

| Serviço | Origem | Porta | Função |
|---|---|---|---|
| `postgres` | Imagem do Hub (`postgres:16`) | 5432 | Banco de dados |
| `api` | Build local (`./api/Dockerfile`) | 8000 | API REST com CRUD |
| `pgadmin` | Imagem do Hub (`dpage/pgadmin4`) | 5050 | UI web para o banco |

### DNS Interno — A Magia do Compose

Na API, a conexão com o banco usa:

```python
DB_HOST = os.getenv("DB_HOST", "postgres")  # ← Nome do serviço!
```

E no `docker-compose.yml`:

```yaml
environment:
  DB_HOST: postgres    # ← Igual ao nome do serviço "postgres:"
```

O Docker Compose cria uma rede automaticamente e registra cada serviço no DNS interno. Assim, `postgres` resolve para o IP do contêiner do PostgreSQL, sem você precisar saber qual é.

---

## 🔬 Passo 2 — Subir o Ambiente

```bash
# Navegue até o diretório deste lab
cd labs/lab-03-compose-fullstack

# Subir todos os serviços (constrói a imagem da API automaticamente)
docker compose up -d
```

**Saída esperada:**

```
[+] Building 12.5s (10/10) FINISHED
 => [api] ...
[+] Running 3/3
 ✔ Network lab-03-compose-fullstack_default  Created
 ✔ Container lab03-postgres                  Healthy
 ✔ Container lab03-api                       Started
```

### Verificar

```bash
# Ver serviços em execução
docker compose ps

# Saída esperada:
# NAME             SERVICE    STATUS    PORTS
# lab03-postgres   postgres   running   0.0.0.0:5432->5432/tcp
# lab03-api        api        running   0.0.0.0:8000->8000/tcp
```

---

## 🔬 Passo 3 — Testar a API

### Via `curl`

```bash
# Página inicial
curl http://localhost:8000
# → {"mensagem":"🐳 API Fullstack — Docker Compose Lab", ...}

# Listar tarefas (3 tarefas de exemplo já existem!)
curl http://localhost:8000/tarefas
# → {"total":3, "tarefas":[{"id":1,"titulo":"Estudar Docker",...}, ...]}

# Criar nova tarefa
curl -X POST http://localhost:8000/tarefas \
  -H "Content-Type: application/json" \
  -d '{"titulo": "Dominar Docker Compose"}'
# → {"mensagem":"Tarefa criada com sucesso! ✅", ...}

# Marcar tarefa como concluída
curl -X PATCH http://localhost:8000/tarefas/1/concluir
# → {"mensagem":"Tarefa 'Estudar Docker' concluída! 🎉", ...}

# Verificar saúde (API + banco)
curl http://localhost:8000/health
# → {"status":"healthy","database":"connected", ...}
```

### Via Navegador

- **Documentação interativa:** http://localhost:8000/docs
- **Health check:** http://localhost:8000/health

---

## 🔬 Passo 4 — Testar Persistência de Dados

Este é o teste mais importante: os dados sobrevivem à destruição dos contêineres?

```bash
# 1. Criar uma tarefa personalizada
curl -X POST http://localhost:8000/tarefas \
  -H "Content-Type: application/json" \
  -d '{"titulo": "Tarefa que deve sobreviver!"}'

# 2. Verificar que existe
curl http://localhost:8000/tarefas
# → Total: 5 (3 originais + "Dominar Docker Compose" + "Tarefa que deve sobreviver!")

# 3. DESTRUIR todos os contêineres (mas NÃO os volumes!)
docker compose down

# 4. Verificar: contêineres foram removidos
docker compose ps
# → (vazio)

# 5. Subir novamente
docker compose up -d

# 6. OS DADOS PERSISTIRAM! 🎉
curl http://localhost:8000/tarefas
# → Total: 5 — mesmos dados de antes!
```

> 💡 **Por que funciona:** Os dados do PostgreSQL estão no volume `pgdata`, que sobrevive ao `docker compose down`. Apenas `docker compose down -v` (com a flag `-v`) removeria os volumes.

---

## 🔬 Passo 5 — pgAdmin (Opcional)

O pgAdmin é uma interface web para gerenciar o PostgreSQL. Está configurado com um `profile`:

```bash
# Subir incluindo o pgAdmin
docker compose --profile tools up -d
```

### Acessar

1. Abra: **http://localhost:5050**
2. Login: `admin@dockerlab.com` / `admin`
3. Clique em **"Add New Server"**
4. Na aba **General**: Name = `Docker Lab`
5. Na aba **Connection**:
   - Host: `postgres` (nome do serviço no Compose!)
   - Port: `5432`
   - Username: `postgres`
   - Password: `segredo`
6. Clique **Save**

Agora você pode visualizar tabelas, executar queries e gerenciar o banco via interface gráfica! 🎉

---

## 🔬 Passo 6 — Ver Logs

```bash
# Logs de todos os serviços
docker compose logs

# Apenas da API, em tempo real
docker compose logs -f api

# Apenas do PostgreSQL
docker compose logs postgres
```

---

## 🔬 Passo 7 — Rebuild após Mudanças

Se você alterar o código da API (`api/app.py`) ou o Dockerfile:

```bash
# Reconstruir e reiniciar
docker compose up -d --build

# Ou rebuild apenas da API
docker compose build api
docker compose up -d
```

---

## 🧹 Limpeza

```bash
# Parar tudo (mantém os dados no volume)
docker compose down

# Parar tudo E remover os dados do banco (⚠️ irreversível!)
# docker compose down -v
```

---

## ✅ O que aprendemos

| Conceito | Detalhe |
|---|---|
| `docker compose up -d` | Sobe todos os serviços em background |
| `docker compose down` | Para tudo, mas mantém volumes |
| `build: context: ./api` | Compila imagem customizada no Compose |
| DNS interno | Serviços se encontram pelo nome (`postgres`) |
| `depends_on + healthcheck` | API espera o banco estar pronto |
| `profiles` | Serviços opcionais (`--profile tools`) |
| Volumes nomeados | Dados persistem entre `down`/`up` |
| `docker compose logs -f` | Ver logs em tempo real |

---

**← Anterior:** [Lab 02 — API Python](../lab-02-api-python/README.md) | **Próximo:** [Lab 04 — Volumes e Redes](../lab-04-volumes-e-redes/README.md) →

# 🧪 Lab 02 — API Python com Dockerfile

> **Objetivo:** Criar uma imagem Docker customizada a partir de um `Dockerfile`, construí-la, executá-la e testá-la. Esta é a abordagem **(b)** — imagens compiladas localmente.

> **Pré-requisito:** Docker instalado. Completar o [Lab 01](../lab-01-hello-docker/README.md) é recomendado.

> **Tempo estimado:** 25 minutos

---

## 📋 O que você vai praticar

- [x] Entender cada instrução do Dockerfile
- [x] Construir uma imagem com `docker build`
- [x] Executar e testar a API
- [x] Entender o `.dockerignore`
- [x] Inspecionar camadas e otimizar o build

---

## 📁 Estrutura deste Lab

```
lab-02-api-python/
├── app.py              ← Código da API (FastAPI)
├── requirements.txt    ← Dependências Python
├── Dockerfile          ← Receita para construir a imagem
├── .dockerignore       ← Arquivos excluídos do build
└── README.md           ← Você está aqui
```

---

## 🔬 Passo 1 — Entender o Código

### `app.py`

A API possui 4 endpoints:

| Endpoint | Método | Descrição |
|---|---|---|
| `/` | GET | Página inicial com info da API |
| `/health` | GET | Health check (usado pelo Docker) |
| `/info` | GET | Informações do ambiente e hostname |
| `/echo` | POST | Recebe JSON e devolve o mesmo |

### `requirements.txt`

Apenas duas dependências com versões **pinadas** (fixas):

```
fastapi==0.115.0
uvicorn[standard]==0.34.0
```

> 💡 **Por que pinar versões?** Se você usar `fastapi` sem versão, hoje pode instalar a 0.115.0, mas amanhã a 0.116.0 com breaking changes. Pinar garante que o build seja **reproduzível**.

---

## 🔬 Passo 2 — Entender o Dockerfile

Abra o [Dockerfile](Dockerfile) e leia os comentários. Aqui está o resumo visual:

```
┌──────────────────────────────────────────────┐
│  FROM python:3.12-slim                       │ Camada 1: SO + Python (~155 MB)
├──────────────────────────────────────────────┤
│  COPY requirements.txt .                     │ Camada 2: Arquivo de deps (~1 KB)
│  RUN pip install --no-cache-dir -r ...       │ Camada 3: Bibliotecas (~30 MB)
├──────────────────────────────────────────────┤
│  COPY app.py .                               │ Camada 4: Código (~3 KB)
├──────────────────────────────────────────────┤
│  RUN adduser appuser                         │ Camada 5: Usuário não-root
│  USER appuser                                │
│  CMD ["python", "app.py"]                    │ Comando de inicialização
└──────────────────────────────────────────────┘
```

**A ordem importa!** As dependências (`requirements.txt`) mudam raramente. O código (`app.py`) muda frequentemente. Ao copiar dependências ANTES do código:
- Se você mudar apenas o código → camadas 1-3 vêm do **cache** → build em **segundos** ⚡
- Se você mudar dependências → camadas 3-5 são recriadas → build mais lento (esperado)

---

## 🔬 Passo 3 — Entender o `.dockerignore`

Abra o [.dockerignore](.dockerignore). Sem ele:

```
$ docker build -t api .
Sending build context to Docker daemon  450MB   😱
```

Com ele:

```
$ docker build -t api .
Sending build context to Docker daemon  5.12kB  ✅
```

O `.dockerignore` exclui `.git`, `__pycache__`, `venv` e outros arquivos que não precisam estar na imagem.

---

## 🔬 Passo 4 — Construir a Imagem

```bash
# Navegue até o diretório deste lab
cd labs/lab-02-api-python

# Construir a imagem
docker build -t docker-lab-api:1.0 .
```

**Saída esperada (resumida):**

```
[+] Building 15.3s (12/12) FINISHED
 => [1/6] FROM python:3.12-slim
 => [2/6] WORKDIR /app
 => [3/6] COPY requirements.txt .
 => [4/6] RUN pip install --no-cache-dir -r requirements.txt
 => [5/6] COPY app.py .
 => [6/6] RUN adduser --disabled-password --gecos "" appuser
 => exporting to image
 => => naming to docker.io/library/docker-lab-api:1.0
```

### Verificar a imagem criada

```bash
docker images docker-lab-api

# REPOSITORY       TAG   IMAGE ID       SIZE
# docker-lab-api   1.0   abc123def456   195MB
```

### Testar o cache (segunda build)

```bash
# Rode o build novamente SEM mudar nada
docker build -t docker-lab-api:1.0 .

# Saída esperada — todas as camadas vêm do CACHED! 🚀
# => CACHED [2/6] WORKDIR /app
# => CACHED [3/6] COPY requirements.txt .
# => CACHED [4/6] RUN pip install ...
# => CACHED [5/6] COPY app.py .
```

---

## 🔬 Passo 5 — Executar o Contêiner

```bash
docker run -d \
  --name minha-api \
  -p 8000:8000 \
  docker-lab-api:1.0
```

### Verificar

```bash
# Ver se está rodando
docker ps

# Ver os logs
docker logs minha-api
# → 🚀 Iniciando Docker Lab API v1.0.0 na porta 8000
# → INFO:     Uvicorn running on http://0.0.0.0:8000
```

---

## 🔬 Passo 6 — Testar a API

### Via `curl`

```bash
# Endpoint raiz
curl http://localhost:8000
# → {"mensagem":"🐳 Bem-vindo ao Docker Lab API!", ...}

# Health check
curl http://localhost:8000/health
# → {"status":"healthy","timestamp":"2026-05-31T..."}

# Info (note o hostname — é o ID do contêiner!)
curl http://localhost:8000/info
# → {"hostname":"a1b2c3d4e5f6", ...}

# Echo (POST com JSON)
curl -X POST http://localhost:8000/echo \
  -H "Content-Type: application/json" \
  -d '{"nome": "Aluno Docker Lab", "nota": 10}'
# → {"recebido":{"nome":"Aluno Docker Lab","nota":10}, ...}
```

### Via Navegador

Acesse: **http://localhost:8000/docs**

O FastAPI gera automaticamente uma **documentação interativa** (Swagger UI) onde você pode testar todos os endpoints pelo navegador! 🎉

---

## 🔬 Passo 7 — Explorar

### Inspecionar as camadas da imagem

```bash
docker history docker-lab-api:1.0

# Mostra cada camada, o comando que a criou e seu tamanho
```

### Verificar o healthcheck

```bash
# Ver o status de saúde do contêiner
docker inspect --format='{{.State.Health.Status}}' minha-api
# → healthy ✅

# Ver detalhes do último check
docker inspect --format='{{json .State.Health}}' minha-api | python -m json.tool
```

### Verificar que roda como não-root

```bash
docker exec minha-api whoami
# → appuser (não root! ✅)
```

### Sobrescrever o CMD

```bash
# Ao invés de iniciar a API, abrir um shell Python
docker run --rm -it docker-lab-api:1.0 python -c "print('Sobrescrevi o CMD!')"
# → Sobrescrevi o CMD!
```

---

## 🔬 Passo 8 — Customizar via Variáveis de Ambiente

O Dockerfile define variáveis com `ENV`, mas você pode sobrescrevê-las no `docker run`:

```bash
# Parar o contêiner atual
docker rm -f minha-api

# Iniciar com nome e versão customizados
docker run -d \
  --name minha-api-v2 \
  -p 8000:8000 \
  -e APP_NAME="Minha API Customizada" \
  -e APP_VERSION="2.0.0-beta" \
  docker-lab-api:1.0

# Verificar
curl http://localhost:8000
# → {"mensagem":"🐳 Bem-vindo ao Minha API Customizada!", "versao":"2.0.0-beta", ...}
```

---

## 🧹 Limpeza

```bash
docker rm -f minha-api minha-api-v2 2>/dev/null
# A imagem pode ser mantida para uso nos próximos labs
```

---

## ✅ O que aprendemos

| Conceito | Detalhe |
|---|---|
| `Dockerfile` | Receita para construir imagens customizadas |
| `docker build -t nome:tag .` | Constrói a imagem |
| `.dockerignore` | Exclui arquivos do contexto de build |
| Cache de camadas | Dependências antes do código = build rápido |
| `HEALTHCHECK` | Docker verifica se o contêiner está saudável |
| `USER appuser` | Não rodar como root (segurança) |
| `-e CHAVE=valor` | Sobrescrever variáveis de ambiente |

---

**← Anterior:** [Lab 01 — Hello Docker](../lab-01-hello-docker/README.md) | **Próximo:** [Lab 03 — Compose Fullstack](../lab-03-compose-fullstack/README.md) →

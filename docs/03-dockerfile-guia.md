# 📖 03 — Dockerfile & `.dockerignore`

> **Objetivo:** Aprender a criar imagens customizadas com `Dockerfile`, entender cada instrução, aplicar boas práticas de otimização e dominar o `.dockerignore`.

---

## 📄 O que é o Dockerfile?

O **Dockerfile** é um arquivo de texto (sem extensão) que contém **instruções sequenciais** para construir uma imagem Docker. Pense nele como uma "receita automatizada":

1. Começa de uma **imagem base** (ex: Python, Node, Alpine)
2. Instala dependências
3. Copia o código da aplicação
4. Define como a aplicação será executada

Cada instrução gera uma **camada** no sistema de arquivos da imagem.

---

## 🧬 Anatomia Completa

Vamos construir um Dockerfile comentado instrução por instrução:

```dockerfile
# ╔══════════════════════════════════════════════════════════╗
# ║  Dockerfile — API Python de exemplo                     ║
# ╚══════════════════════════════════════════════════════════╝

# ── 1. IMAGEM BASE ──
# Usamos python:3.12-slim (Debian mínimo + Python)
# em vez de python:3.12 (versão completa, ~900 MB desnecessários)
FROM python:3.12-slim

# ── 2. METADADOS ──
# Labels são metadados opcionais — úteis para organização
LABEL maintainer="seu-email@exemplo.com"
LABEL version="1.0"
LABEL description="API de exemplo para o Docker Lab"

# ── 3. VARIÁVEIS DE AMBIENTE ──
# ENV persiste no contêiner em execução
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_PORT=8000

# ── 4. DIRETÓRIO DE TRABALHO ──
# Cria o diretório se não existir e define como "pwd" do contêiner
WORKDIR /app

# ── 5. DEPENDÊNCIAS (cache-friendly) ──
# Copiamos SOMENTE o requirements.txt primeiro.
# Se ele não mudar, o Docker reutiliza o cache desta camada
# e não reinstala as dependências a cada build.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── 6. CÓDIGO DA APLICAÇÃO ──
# Copiamos o restante do código DEPOIS das dependências.
# Como código muda frequentemente, esta camada é recriada,
# mas as camadas anteriores vêm do cache (build rápido! ⚡).
COPY . .

# ── 7. PORTA EXPOSTA ──
# EXPOSE é apenas documentação — não abre a porta de verdade.
# Quem abre é o -p do docker run.
EXPOSE ${APP_PORT}

# ── 8. USUÁRIO NÃO-ROOT ──
# Boa prática de segurança: nunca rode como root em produção
RUN adduser --disabled-password --gecos "" appuser
USER appuser

# ── 9. COMANDO DE INICIALIZAÇÃO ──
# CMD define o comando padrão ao executar o contêiner.
# Pode ser sobrescrito no docker run.
CMD ["python", "app.py"]
```

---

## 📚 Referência de Instruções

### Instruções Fundamentais

| Instrução | O que faz | Exemplo |
|---|---|---|
| `FROM` | Define a imagem base (obrigatória, primeira instrução) | `FROM python:3.12-slim` |
| `WORKDIR` | Define o diretório de trabalho (cria se não existir) | `WORKDIR /app` |
| `COPY` | Copia arquivos/diretórios do host para a imagem | `COPY . .` |
| `ADD` | Como COPY, mas suporta URLs e descompacta `.tar` | `ADD data.tar.gz /app/data/` |
| `RUN` | Executa um comando durante o build (cria nova camada) | `RUN pip install flask` |
| `CMD` | Comando padrão ao iniciar (pode ser sobrescrito) | `CMD ["python", "app.py"]` |
| `ENTRYPOINT` | Comando fixo (não é sobrescrito facilmente) | `ENTRYPOINT ["gunicorn"]` |

### Instruções de Configuração

| Instrução | O que faz | Exemplo |
|---|---|---|
| `ENV` | Define variável de ambiente (persiste no contêiner) | `ENV APP_PORT=8000` |
| `ARG` | Argumento de build (não persiste no contêiner) | `ARG PYTHON_VERSION=3.12` |
| `EXPOSE` | Documenta a porta que o app usa (não abre!) | `EXPOSE 8000` |
| `LABEL` | Metadados da imagem | `LABEL version="1.0"` |
| `USER` | Define o usuário que executará os comandos | `USER appuser` |
| `VOLUME` | Declara ponto de montagem de volume | `VOLUME /app/data` |
| `HEALTHCHECK` | Verificação de saúde do contêiner | Ver exemplo abaixo |

### `CMD` vs `ENTRYPOINT` — Quando usar cada um?

```dockerfile
# ── CMD: Comando padrão, pode ser sobrescrito ──
CMD ["python", "app.py"]
# docker run minha-app                → executa "python app.py"
# docker run minha-app python test.py → executa "python test.py" (sobrescreveu!)

# ── ENTRYPOINT: Comando fixo, argumentos são adicionados ──
ENTRYPOINT ["python"]
CMD ["app.py"]
# docker run minha-app                → executa "python app.py"
# docker run minha-app test.py        → executa "python test.py" (adicionou!)

# ── Combinação comum para CLIs ──
ENTRYPOINT ["gunicorn"]
CMD ["-b", "0.0.0.0:8000", "app:app"]
# docker run minha-app                            → "gunicorn -b 0.0.0.0:8000 app:app"
# docker run minha-app -b 0.0.0.0:9000 app:app   → sobrescreve apenas os argumentos
```

### `HEALTHCHECK` — Verificação de Saúde

```dockerfile
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1
```

O Docker verifica periodicamente se o contêiner está saudável. Estados possíveis:
- `healthy` — o healthcheck passou ✅
- `unhealthy` — falhou 3 vezes consecutivas ❌
- `starting` — ainda na fase inicial ⏳

---

## 🏗️ Multi-Stage Builds

Imagine que você precisa compilar uma aplicação Go. O compilador ocupa 500 MB, mas o binário final tem apenas 10 MB. Sem multi-stage, a imagem final carrega os 500 MB desnecessários!

O **multi-stage build** resolve isso usando vários `FROM` no mesmo Dockerfile:

```dockerfile
# ╔══════════════════════════════════════════════════╗
# ║  STAGE 1: Build (imagem pesada, com ferramentas) ║
# ╚══════════════════════════════════════════════════╝
FROM python:3.12 AS builder

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --target=/app/deps -r requirements.txt

# ╔══════════════════════════════════════════════════╗
# ║  STAGE 2: Runtime (imagem leve, só o necessário) ║
# ╚══════════════════════════════════════════════════╝
FROM python:3.12-slim AS runtime

WORKDIR /app

# Copia APENAS as dependências instaladas do stage anterior
COPY --from=builder /app/deps /usr/local/lib/python3.12/site-packages/

# Copia o código
COPY . .

# Imagem final: slim + código + deps. Sem compiladores!
USER 1000
CMD ["python", "app.py"]
```

**Resultado:**

| | Sem Multi-Stage | Com Multi-Stage |
|---|---|---|
| **Tamanho** | ~900 MB | ~170 MB |
| **Segurança** | Compiladores, headers | Apenas runtime |
| **Superfície de ataque** | Grande | Mínima |

---

## 🚫 O Arquivo `.dockerignore`

### O que é?

Quando você executa `docker build`, o Docker envia **todo o conteúdo do diretório** (o "contexto de build") para o daemon. O `.dockerignore` exclui arquivos desse contexto.

### Por que é importante?

Sem `.dockerignore`:

```
$ docker build -t app .
Sending build context to Docker daemon  450MB   ← 😱 node_modules, .git, dados
```

Com `.dockerignore`:

```
$ docker build -t app .
Sending build context to Docker daemon  2.5MB   ← ✅ Rápido e limpo
```

### Exemplo Completo Comentado

```text
# ═══════════════════════════════════════════════════
# .dockerignore
# ═══════════════════════════════════════════════════

# ── Controle de Versão ──
# O .git pode ter centenas de MB de histórico
.git
.gitignore

# ── Dependências (reinstaladas pelo RUN) ──
__pycache__/
*.pyc
*.pyo
venv/
.venv/
node_modules/

# ── Variáveis de Ambiente (SENSÍVEIS!) ──
# NUNCA envie senhas para dentro da imagem
.env
.env.*
*.key
*.pem

# ── Documentação e Testes ──
docs/
tests/
*.md
LICENSE
CHANGELOG

# ── IDE e Editores ──
.vscode/
.idea/
*.swp
*.swo

# ── Docker (evitar confusão) ──
Dockerfile*
docker-compose*.yml

# ── Artefatos de Build ──
dist/
build/
*.egg-info/

# ── Dados locais ──
data/
output/
*.log
```

### Regras de Sintaxe

| Padrão | Significado | Exemplo |
|---|---|---|
| `arquivo` | Exclui arquivo/diretório com esse nome | `.git` |
| `*.ext` | Exclui por extensão | `*.pyc` |
| `dir/` | Exclui diretório inteiro | `node_modules/` |
| `!exceção` | Re-inclui algo que foi excluído | `!README.md` |
| `**/padrão` | Qualquer profundidade | `**/*.log` |

**Exemplo com exceção:**
```text
# Exclui todos os .md
*.md

# Mas mantém o README (exceção)
!README.md
```

---

## ✅ Boas Práticas vs ❌ Anti-Patterns

### 1. Imagem Base

```dockerfile
# ✅ BOM: Imagem slim/alpine (menor, mais segura)
FROM python:3.12-slim

# ❌ RUIM: Imagem completa (900 MB de coisas desnecessárias)
FROM python:3.12

# ❌ PÉSSIMO: Tag flutuante em produção
FROM python:latest
```

### 2. Ordem de COPY (Cache de Camadas)

```dockerfile
# ✅ BOM: Dependências primeiro, código depois
COPY requirements.txt .          # ← Muda raramente
RUN pip install -r requirements.txt
COPY . .                         # ← Muda frequentemente
# Resultado: Quando só o código muda, pip install vem do cache! ⚡

# ❌ RUIM: Tudo junto
COPY . .                         # ← Qualquer mudança no código...
RUN pip install -r requirements.txt  # ← ...invalida esta camada também 🐌
```

### 3. Agrupamento de RUN

```dockerfile
# ✅ BOM: Agrupar comandos relacionados (1 camada)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
      curl \
      ca-certificates && \
    rm -rf /var/lib/apt/lists/*

# ❌ RUIM: Múltiplos RUN para o mesmo objetivo (3 camadas)
RUN apt-get update
RUN apt-get install -y curl ca-certificates
RUN rm -rf /var/lib/apt/lists/*
```

### 4. Segurança

```dockerfile
# ✅ BOM: Criar usuário não-root
RUN adduser --disabled-password --gecos "" appuser
USER appuser
CMD ["python", "app.py"]

# ❌ RUIM: Rodar como root (padrão)
CMD ["python", "app.py"]  # ← Está rodando como root!
```

### 5. Limpeza na Mesma Camada

```dockerfile
# ✅ BOM: Limpar na mesma camada que instalou
RUN pip install --no-cache-dir -r requirements.txt

# ✅ BOM: Remover cache do apt na mesma camada
RUN apt-get update && \
    apt-get install -y curl && \
    rm -rf /var/lib/apt/lists/*

# ❌ RUIM: Limpeza em camada separada (o espaço já foi consumido!)
RUN apt-get update && apt-get install -y curl
RUN rm -rf /var/lib/apt/lists/*  # ← Não reduz o tamanho da imagem!
```

---

## 🧪 Exercício Rápido

Dado este Dockerfile, identifique **3 problemas**:

```dockerfile
FROM python:latest
COPY . .
WORKDIR /app
RUN pip install -r requirements.txt
RUN apt-get update
RUN apt-get install -y curl vim nano
EXPOSE 8000
CMD python app.py
```

<details>
<summary>🔍 Ver resposta</summary>

1. **`FROM python:latest`** — Use tag fixa (`python:3.12-slim`)
2. **`COPY . .` antes de `WORKDIR`** — O COPY será feito em `/`, não em `/app`. Inverta a ordem.
3. **`COPY . .` antes de `pip install`** — Qualquer mudança no código quebra o cache de dependências. Copie `requirements.txt` primeiro.
4. **Três `RUN` separados** — Agrupe em um único `RUN` com `&&`.
5. **`vim nano` instalados** — Desnecessários em produção; inflam a imagem.
6. **`CMD python app.py`** — Use a forma exec: `CMD ["python", "app.py"]` (trata sinais corretamente).
7. **Sem `.dockerignore`** — Sem ele, `.git`, `__pycache__`, etc. são copiados.
8. **Sem `USER`** — A aplicação roda como root.

</details>

---

**← Anterior:** [02 — Comandos Essenciais](02-comandos-essenciais.md) | **Próximo:** [04 — Volumes e Persistência](04-volumes-e-persistencia.md) →

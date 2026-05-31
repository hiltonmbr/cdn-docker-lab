# 📖 04 — Volumes e Persistência de Dados

> **Objetivo:** Entender por que dados dentro de contêineres são efêmeros, aprender os tipos de volume e dominar a persistência de dados com exemplos práticos.

---

## ⚡ O Problema: Dados Efêmeros

Por padrão, tudo que um contêiner escreve no seu sistema de arquivos é **temporário**. Quando o contêiner é removido (`docker rm`), seus dados vão junto.

### Demonstração Prática

```bash
# 1. Criar um contêiner e escrever um arquivo dentro dele
docker run -it --name teste alpine:3.20 sh
echo "Dados importantes!" > /tmp/meu-arquivo.txt
cat /tmp/meu-arquivo.txt   # → "Dados importantes!"
exit

# 2. O contêiner parou, mas ainda existe
docker ps -a | grep teste   # → STATUS: Exited

# 3. Iniciar novamente — o arquivo ainda está lá!
docker start -ai teste
cat /tmp/meu-arquivo.txt   # → "Dados importantes!" ✅

# 4. Mas se REMOVERMOS o contêiner...
exit
docker rm teste

# 5. Criar um novo contêiner com a mesma imagem
docker run -it --name teste2 alpine:3.20 sh
cat /tmp/meu-arquivo.txt   # → "No such file or directory" ❌
```

**Conclusão:** Dados sobrevivem a `stop`/`start`, mas **não sobrevivem a `rm`**.

> 💡 Isso é **intencional** — contêineres são descartáveis por design. Mas aplicações reais (bancos de dados, uploads, modelos de ML) precisam que dados persistam. A solução são os **Volumes**.

---

## 📦 Tipos de Armazenamento Persistente

O Docker oferece três mecanismos para persistir dados:

```
┌─────────────────────────────────────────────────────────────┐
│                    Sistema do Host                          │
│                                                             │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │   Volume     │  │  Bind Mount  │  │      tmpfs       │   │
│  │  Nomeado     │  │              │  │    (só Linux)    │   │
│  │             │  │              │  │                  │   │
│  │ /var/lib/    │  │ /home/user/  │  │   (memória RAM)  │   │
│  │ docker/      │  │ projeto/     │  │                  │   │
│  │ volumes/     │  │ src/         │  │                  │   │
│  │ pgdata/      │  │              │  │                  │   │
│  └──────┬──────┘  └──────┬───────┘  └────────┬─────────┘   │
│         │                │                    │             │
│  ═══════╪════════════════╪════════════════════╪═══════════  │
│         │                │                    │             │
│  ┌──────┴────────────────┴────────────────────┴──────────┐  │
│  │              Contêiner Docker                          │  │
│  │  /var/lib/postgresql/data  ← volume nomeado            │  │
│  │  /app/src                  ← bind mount                │  │
│  │  /app/cache                ← tmpfs                     │  │
│  └────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Comparação

| Tipo | Gerenciado por | Caso de Uso | Dados sobrevivem `rm`? |
|---|---|---|---|
| **Volume Nomeado** | Docker | Bancos de dados, dados de produção | ✅ Sim |
| **Bind Mount** | Você | Desenvolvimento (edita no host, roda no contêiner) | ✅ Sim (está no host) |
| **tmpfs** | Kernel | Cache temporário, dados sensíveis em RAM | ❌ Não (RAM) |

---

## 🔹 Volume Nomeado (Recomendado para Produção)

O Docker cria e gerencia o volume em `/var/lib/docker/volumes/`. Você não precisa saber o caminho exato — o Docker cuida disso.

### Criação Implícita (no `docker run`)

```bash
# Docker cria o volume "pgdata" automaticamente se não existir
docker run -d \
  --name meu-postgres \
  -e POSTGRES_PASSWORD=segredo \
  -v pgdata:/var/lib/postgresql/data \
  -p 5432:5432 \
  postgres:16
```

### Criação Explícita

```bash
# Criar o volume antes de usar
docker volume create pgdata

# Usar o volume pré-criado
docker run -d \
  --name meu-postgres \
  -e POSTGRES_PASSWORD=segredo \
  -v pgdata:/var/lib/postgresql/data \
  postgres:16
```

### Teste de Persistência

```bash
# 1. Subir PostgreSQL com volume
docker run -d --name pg \
  -e POSTGRES_PASSWORD=segredo \
  -v pgdata:/var/lib/postgresql/data \
  postgres:16

# 2. Criar uma tabela com dados
docker exec -it pg psql -U postgres -c "
  CREATE TABLE alunos (id SERIAL, nome TEXT);
  INSERT INTO alunos (nome) VALUES ('Maria'), ('João'), ('Ana');
  SELECT * FROM alunos;
"
#  id | nome
# ----+-------
#   1 | Maria
#   2 | João
#   3 | Ana

# 3. Remover o contêiner (DESTRUIR o contêiner!)
docker rm -f pg

# 4. Criar um NOVO contêiner com o MESMO volume
docker run -d --name pg2 \
  -e POSTGRES_PASSWORD=segredo \
  -v pgdata:/var/lib/postgresql/data \
  postgres:16

# 5. Os dados sobreviveram! 🎉
docker exec -it pg2 psql -U postgres -c "SELECT * FROM alunos;"
#  id | nome
# ----+-------
#   1 | Maria
#   2 | João
#   3 | Ana
```

> 💡 **Por que isso funciona:** Os dados estão no **volume** (`pgdata`), não no contêiner. Destruir o contêiner não afeta o volume.

---

## 🔸 Bind Mount (Ideal para Desenvolvimento)

Mapeia uma pasta **específica do host** para dentro do contêiner. Mudanças são refletidas em **tempo real** nos dois sentidos.

```bash
# Mapear o diretório atual para /app/src dentro do contêiner
docker run -d \
  --name dev-app \
  -v $(pwd)/src:/app/src \
  -p 8000:8000 \
  minha-api:1.0
```

### Fluxo de Desenvolvimento com Bind Mount

```
  Seu Editor (VS Code)          Contêiner Docker
  ┌──────────────────┐         ┌──────────────────┐
  │  ~/projeto/src/  │ ◄─────► │  /app/src/       │
  │                  │  bind   │                  │
  │  app.py ✏️       │  mount  │  app.py          │
  │  utils.py        │         │  utils.py        │
  └──────────────────┘         └──────────────────┘
        │                              │
        │  Salvar arquivo              │  Servidor recarrega
        │  no editor                   │  automaticamente
        ▼                              ▼
  Mudança instantânea          Resultado visível
  no host                      no navegador
```

### Bind Mount vs Volume Nomeado — Quando usar?

| Cenário | Recomendação |
|---|---|
| Banco de dados em produção | 🔹 Volume Nomeado |
| Desenvolvimento (hot-reload) | 🔸 Bind Mount |
| Compartilhar dados entre contêineres | 🔹 Volume Nomeado |
| Extrair artefatos gerados (relatórios, gráficos) | 🔸 Bind Mount |
| Configurações que mudam entre ambientes | 🔸 Bind Mount |

---

## 🔧 Gerenciando Volumes

```bash
# ── Listar todos os volumes ──
docker volume ls

# Saída esperada:
# DRIVER    VOLUME NAME
# local     pgdata
# local     redis-data
# local     a1b2c3d4e5f6   ← volume anônimo (sem nome, difícil de gerenciar)

# ── Inspecionar um volume (ver caminho no disco) ──
docker volume inspect pgdata

# Saída (resumida):
# [
#   {
#     "Name": "pgdata",
#     "Mountpoint": "/var/lib/docker/volumes/pgdata/_data",
#     "Driver": "local",
#     "CreatedAt": "2026-05-31T10:00:00Z"
#   }
# ]

# ── Remover um volume específico ──
docker volume rm pgdata
# ⚠️ Falha se algum contêiner estiver usando o volume

# ── Remover TODOS os volumes não utilizados ──
docker volume prune
# ⚠️ CUIDADO! Dados de bancos antigos serão perdidos permanentemente!
```

> ⚠️ **Regra de ouro:** Nunca execute `docker volume prune` sem antes verificar quais volumes existem com `docker volume ls`. Dados de bancos de dados podem ser irrecuperáveis!

---

## 🐙 Volumes no Docker Compose

No Compose, volumes são declarados na seção `volumes:` do arquivo:

```yaml
services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: segredo
    volumes:
      # Volume nomeado: dados persistem entre restarts
      - pgdata:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  app:
    build: .
    volumes:
      # Bind mount: desenvolvimento com hot-reload
      - ./src:/app/src
    ports:
      - "8000:8000"

# Declaração obrigatória dos volumes nomeados
volumes:
  pgdata:
    # driver: local  ← padrão, pode omitir
```

**Importante:** Volumes nomeados usados nos serviços devem ser declarados na seção `volumes:` de nível superior (no final do arquivo).

### `docker compose down` e Volumes

```bash
# Para serviços, mas MANTÉM os volumes (dados preservados)
docker compose down

# Para serviços E REMOVE os volumes (dados perdidos!)
docker compose down -v
#                    ↑ CUIDADO com esta flag!
```

---

## 📝 Resumo

| Conceito | Descrição |
|---|---|
| **Dados efêmeros** | Dados dentro do contêiner são perdidos ao removê-lo |
| **Volume nomeado** | Gerenciado pelo Docker, ideal para produção e bancos |
| **Bind mount** | Pasta do host mapeada no contêiner, ideal para dev |
| **tmpfs** | Dados em RAM, não persiste (cache temporário) |
| `docker volume ls` | Listar volumes |
| `docker volume inspect` | Ver detalhes (caminho no disco) |
| `docker volume prune` | ⚠️ Remover volumes não utilizados |
| `docker compose down -v` | ⚠️ Remove contêineres E volumes |

---

**← Anterior:** [03 — Dockerfile & .dockerignore](03-dockerfile-guia.md) | **Próximo:** [05 — Redes](05-redes.md) →

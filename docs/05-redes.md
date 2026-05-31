# 📖 05 — Redes Docker

> **Objetivo:** Entender como contêineres se comunicam entre si e com o mundo externo, usando redes Docker e o DNS interno.

---

## 🤔 O Problema: Como Contêineres se Encontram?

Imagine que você tem dois contêineres: uma API Python e um banco PostgreSQL. A API precisa se conectar ao banco, mas **cada contêiner tem seu próprio IP**, que muda toda vez que é recriado.

```python
# ❌ Isso não funciona — o IP muda a cada docker run!
engine = create_engine("postgresql://postgres:segredo@172.17.0.3:5432/meubanco")
```

A solução são as **redes Docker**: quando contêineres estão na mesma rede nomeada, eles se encontram **pelo nome** via DNS interno.

```python
# ✅ Usando o NOME do contêiner/serviço — funciona sempre!
engine = create_engine("postgresql://postgres:segredo@postgres:5432/meubanco")
#                                                      ^^^^^^^^
#                                            Nome do serviço = hostname DNS
```

---

## 🌐 Tipos de Rede Docker

O Docker oferece diferentes drivers de rede, cada um para um cenário:

### Visão Geral

```
┌──────────────────────────────────────────────────────────────────┐
│                          Host                                    │
│                                                                  │
│  ┌─── bridge (padrão) ───────────────────────────────────────┐  │
│  │  ┌──────────┐    ┌──────────┐    ┌──────────┐            │  │
│  │  │ Contêiner│    │ Contêiner│    │ Contêiner│            │  │
│  │  │   App    │◄──►│  Banco   │◄──►│  Cache   │            │  │
│  │  │ 172.18.  │    │ 172.18.  │    │ 172.18.  │            │  │
│  │  │  0.2     │    │  0.3     │    │  0.4     │            │  │
│  │  └──────────┘    └──────────┘    └──────────┘            │  │
│  │                 Rede Interna (isolada)                    │  │
│  │            DNS: contêineres se veem por nome              │  │
│  └──────────────────────────────────────────────────────────┘  │
│                           │ -p 8080:80                          │
│                           ▼                                      │
│                    Porta 8080 acessível                          │
│                    externamente                                  │
└──────────────────────────────────────────────────────────────────┘
```

### Comparação dos Drivers

| Driver | Descrição | Contêineres se veem? | Acesso externo? | Quando usar? |
|---|---|---|---|---|
| **bridge** | Rede privada virtual no host | ✅ Por nome (DNS) | Sim, via `-p` | 95% dos casos (padrão) |
| **host** | Contêiner usa a rede do host diretamente | N/A | Sim, sem `-p` | Performance máxima |
| **none** | Sem rede — contêiner isolado | ❌ | ❌ | Segurança máxima |
| **overlay** | Rede distribuída entre hosts | ✅ | Sim | Docker Swarm / clusters |

---

## 🔹 Rede Bridge (Padrão)

Toda instalação Docker cria uma rede bridge padrão chamada `bridge`. **Porém**, ela tem uma limitação: contêineres na rede padrão **não se encontram por nome** (apenas por IP).

### Rede Bridge Padrão vs Rede Nomeada

```bash
# ── Rede bridge PADRÃO (sem --network) ──
docker run -d --name app1 nginx:latest
docker run -d --name app2 nginx:latest

# Tentando pingar app1 a partir de app2:
docker exec app2 ping app1
# ❌ "ping: app1: Name or service not known"
# Na rede padrão, DNS por nome NÃO funciona!

# ── Rede bridge NOMEADA (recomendada) ──
docker network create minha-rede
docker run -d --name app3 --network minha-rede nginx:latest
docker run -d --name app4 --network minha-rede nginx:latest

# Agora funciona!
docker exec app4 ping app3
# ✅ "PING app3 (172.20.0.2): 56 data bytes"
```

> 💡 **Regra:** Sempre crie redes **nomeadas**. Nunca dependa da rede bridge padrão.

---

## 🛠️ Criando Redes e Conectando Contêineres

### Fluxo Completo: API + Banco na Mesma Rede

```bash
# 1. Criar a rede
docker network create rede-projeto

# 2. Subir o PostgreSQL na rede
docker run -d \
  --name postgres \
  --network rede-projeto \
  -e POSTGRES_PASSWORD=segredo \
  -e POSTGRES_DB=meubanco \
  postgres:16

# 3. Subir a API na mesma rede
docker run -d \
  --name api \
  --network rede-projeto \
  -e DATABASE_HOST=postgres \
  -e DATABASE_PORT=5432 \
  -p 8000:8000 \
  minha-api:1.0

# 4. A API se conecta ao banco usando "postgres" como hostname
# Internamente: postgresql://postgres:segredo@postgres:5432/meubanco
#                                              ^^^^^^^^
#                                    Nome do contêiner = DNS automático
```

### Diagrama do Fluxo de Rede

```
  Internet / Navegador
         │
         │ http://localhost:8000
         │
  ═══════╪════════════════════════════════════
         │        HOST (sua máquina)
         │
         │ -p 8000:8000
         ▼
  ┌──────────── rede-projeto ──────────────┐
  │                                        │
  │  ┌──────────┐      ┌──────────────┐   │
  │  │   API    │      │  PostgreSQL  │   │
  │  │  :8000   │─────►│    :5432     │   │
  │  │          │ DNS  │              │   │
  │  │ "api"    │      │ "postgres"   │   │
  │  └──────────┘      └──────────────┘   │
  │                                        │
  │   DNS Interno: contêineres se          │
  │   encontram pelo --name                │
  └────────────────────────────────────────┘
```

**Pontos-chave:**
- A **API** é acessível externamente via `-p 8000:8000`
- O **PostgreSQL** **não tem `-p`** — só é acessível por contêineres na mesma rede
- Contêineres se encontram pelo **nome** (DNS interno do Docker)

---

## 🔸 Rede Host

O contêiner usa diretamente a rede do host — sem isolamento, sem mapeamento de porta.

```bash
# O Nginx escuta diretamente na porta 80 do host
docker run -d --name nginx-host --network host nginx:latest

# Acesse: http://localhost:80 (sem -p necessário!)
```

**Quando usar:**
- Aplicações que precisam de **máxima performance de rede** (sem overhead do NAT)
- Aplicações que precisam escutar em **muitas portas** (sem mapear cada uma)

**Desvantagens:**
- ❌ Sem isolamento de rede
- ❌ Conflitos de porta com o host
- ❌ Não funciona no Docker Desktop (macOS/Windows) — apenas Linux nativo

---

## 🔒 Rede None (Isolamento Total)

O contêiner fica sem nenhuma interface de rede.

```bash
docker run -d --name isolado --network none alpine:3.20 sleep infinity

# Sem rede!
docker exec isolado ping google.com
# ❌ "ping: bad address 'google.com'"
```

**Quando usar:** Processamento de dados sensíveis que não deve ter acesso à rede.

---

## 🌍 Isolamento Entre Projetos

Uma grande vantagem das redes Docker é o **isolamento entre projetos**. Contêineres em redes diferentes **não se veem**:

```bash
# Projeto A (e-commerce)
docker network create rede-ecommerce
docker run -d --name pg-ecommerce --network rede-ecommerce postgres:16
docker run -d --name api-ecommerce --network rede-ecommerce api-loja:1.0

# Projeto B (analytics)
docker network create rede-analytics
docker run -d --name pg-analytics --network rede-analytics postgres:16
docker run -d --name jupyter --network rede-analytics jupyter/minimal-notebook

# api-ecommerce NÃO consegue acessar pg-analytics (redes diferentes ✅)
# jupyter NÃO consegue acessar pg-ecommerce (isolamento ✅)
```

### Contêiner em Múltiplas Redes

Um contêiner pode estar em **mais de uma rede** simultaneamente:

```bash
# O serviço de monitoramento precisa ver todos os projetos
docker network connect rede-ecommerce monitoramento
docker network connect rede-analytics monitoramento
```

---

## 🔧 Comandos de Rede

```bash
# ── Listar todas as redes ──
docker network ls

# Saída esperada:
# NETWORK ID     NAME              DRIVER    SCOPE
# a1b2c3d4e5f6   bridge            bridge    local    ← rede padrão
# f6g7h8i9j0k1   host              host      local    ← rede do host
# l2m3n4o5p6q7   none              null      local    ← sem rede
# r8s9t0u1v2w3   rede-projeto      bridge    local    ← criada por você

# ── Inspecionar uma rede ──
docker network inspect rede-projeto

# Mostra:
# - Contêineres conectados e seus IPs
# - Subnet e gateway
# - Driver e configuração

# ── Conectar contêiner existente a uma rede ──
docker network connect rede-projeto outro-servico

# ── Desconectar ──
docker network disconnect rede-projeto outro-servico

# ── Remover uma rede (sem contêineres conectados) ──
docker network rm rede-projeto

# ── Remover todas as redes não utilizadas ──
docker network prune
```

---

## 🐙 Redes no Docker Compose

O Compose simplifica drasticamente o gerenciamento de redes:

```yaml
services:
  api:
    build: .
    ports:
      - "8000:8000"
    networks:
      - backend

  postgres:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: segredo
    networks:
      - backend

  nginx:
    image: nginx:latest
    ports:
      - "80:80"
    networks:
      - frontend
      - backend   # Nginx se conecta a ambas as redes

networks:
  frontend:       # Rede para tráfego externo
  backend:        # Rede interna para API ↔ Banco
```

> 💡 **Rede padrão do Compose:** Se você **não declarar** nenhuma rede, o Compose cria automaticamente uma rede `<nome-do-projeto>_default` e conecta todos os serviços nela. Na maioria dos casos, isso é suficiente — só declare redes explícitas se precisar de isolamento entre grupos de serviços.

---

## 📝 Resumo

| Conceito | Descrição |
|---|---|
| **bridge (nomeada)** | Rede privada com DNS interno — use para 95% dos casos |
| **host** | Sem isolamento — performance máxima (só Linux) |
| **none** | Sem rede — isolamento total |
| **DNS interno** | Contêineres na mesma rede se encontram pelo `--name` |
| **Isolamento** | Redes diferentes não se comunicam |
| **Compose** | Cria rede `default` automaticamente para todos os serviços |

---

**← Anterior:** [04 — Volumes e Persistência](04-volumes-e-persistencia.md) | **Próximo:** [06 — Docker Compose](06-docker-compose.md) →

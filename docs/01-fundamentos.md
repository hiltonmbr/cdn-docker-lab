# 📖 01 — Fundamentos do Docker

> **Objetivo:** Entender os conceitos essenciais antes de tocar no terminal. Ao final desta leitura, você saberá diferenciar imagens de contêineres, entender o sistema de camadas e conhecer o Docker Hub.

---

## 🤔 Por que Docker?

Imagine que você desenvolveu uma aplicação Python no seu notebook. Tudo funciona perfeitamente. Aí você envia o código para um colega e...

```
ModuleNotFoundError: No module named 'pandas'
```

Ou pior: funciona no notebook do colega, mas quebra no servidor de produção porque a versão do Python é diferente.

Esse é o clássico problema **"Funciona na minha máquina"** 🤷‍♂️

### A Solução: Contêineres

O Docker resolve isso empacotando sua aplicação **junto com todas as suas dependências** (sistema operacional mínimo, runtime, bibliotecas) em uma unidade portátil chamada **contêiner**.

| | Sem Docker | Com Docker |
|---|---|---|
| **Dependências** | Instaladas manualmente em cada máquina | Declaradas no `Dockerfile`, instaladas automaticamente |
| **Reprodutibilidade** | "Funciona na minha máquina" | Funciona em **qualquer** máquina |
| **Isolamento** | Conflitos entre versões de bibliotecas | Cada contêiner é um mundo separado |
| **Deploy** | Manual, propenso a erros | Um comando: `docker run` |

---

## 🐳 Docker vs Máquinas Virtuais

Se você já usou VirtualBox ou Proxmox, sabe que VMs também resolvem o problema de isolamento. Mas há uma diferença crucial:

```
┌─────────────────────────────────────────────────────┐
│              Máquinas Virtuais (VMs)                │
│                                                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐          │
│  │  App A   │  │  App B   │  │  App C   │          │
│  │  Libs    │  │  Libs    │  │  Libs    │          │
│  │ SO Guest │  │ SO Guest │  │ SO Guest │  ← Cada VM│
│  │ (Ubuntu) │  │ (Debian) │  │ (Alpine) │    tem um │
│  └──────────┘  └──────────┘  └──────────┘    SO     │
│  ┌──────────────────────────────────────┐    completo│
│  │          Hypervisor (VMM)            │          │
│  └──────────────────────────────────────┘          │
│  ┌──────────────────────────────────────┐          │
│  │       Sistema Operacional Host       │          │
│  └──────────────────────────────────────┘          │
│  ┌──────────────────────────────────────┐          │
│  │            Hardware Físico           │          │
│  └──────────────────────────────────────┘          │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│                  Contêineres Docker                 │
│                                                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐          │
│  │  App A   │  │  App B   │  │  App C   │          │
│  │  Libs    │  │  Libs    │  │  Libs    │          │
│  └──────────┘  └──────────┘  └──────────┘  ← Sem SO│
│  ┌──────────────────────────────────────┐    guest! │
│  │          Docker Engine               │          │
│  └──────────────────────────────────────┘          │
│  ┌──────────────────────────────────────┐          │
│  │   Sistema Operacional Host (kernel   │ ← Kernel │
│  │        compartilhado)                │  compart.│
│  └──────────────────────────────────────┘          │
│  ┌──────────────────────────────────────┐          │
│  │            Hardware Físico           │          │
│  └──────────────────────────────────────┘          │
└─────────────────────────────────────────────────────┘
```

| Aspecto | VM | Contêiner |
|---|---|---|
| **Startup** | Minutos | Milissegundos |
| **Tamanho** | GBs (SO completo) | MBs (apenas o necessário) |
| **Isolamento** | Total (kernel próprio) | Processo (kernel compartilhado) |
| **Overhead** | Alto (CPU, RAM, disco) | Mínimo |
| **Densidade** | ~10 VMs por servidor | ~100+ contêineres por servidor |

> 💡 **Regra prática:** Use VMs quando precisa de SOs diferentes (Windows + Linux) ou isolamento total. Use contêineres para aplicações homogêneas que precisam escalar.

---

## 🖼️ Imagem vs Contêiner

Esses são os dois conceitos mais importantes do Docker. A analogia mais útil:

> **Imagem** = Receita de bolo (template imutável)
> **Contêiner** = Bolo pronto (instância em execução)

Ou, se você programa:

> **Imagem** = Classe
> **Contêiner** = Objeto (instância da classe)

### Imagem Docker

Uma **imagem** é um pacote **somente-leitura** que contém:
- Um sistema de arquivos base (ex: Ubuntu mínimo, Alpine Linux)
- O runtime da linguagem (ex: Python 3.12)
- As dependências da aplicação (ex: Flask, pandas)
- O código da aplicação
- Configurações e o comando de inicialização

**Características:**
- ✅ **Imutável** — uma vez criada, nunca muda
- ✅ **Versionada** — identificada por `nome:tag` (ex: `python:3.12-slim`)
- ✅ **Portátil** — funciona igual em qualquer máquina com Docker
- ✅ **Compartilhável** — pode ser publicada no Docker Hub

### Contêiner Docker

Um **contêiner** é uma instância em execução de uma imagem. Quando você faz `docker run`, o Docker:

1. Pega a imagem (download do Hub se necessário)
2. Cria uma **camada de escrita** sobre a imagem (copy-on-write)
3. Configura rede, volumes e variáveis de ambiente
4. Executa o comando definido na imagem (`CMD` ou `ENTRYPOINT`)

**Características:**
- 🔄 **Efêmero** — pode ser criado, parado, reiniciado e destruído
- ✏️ **Camada de escrita** — alterações feitas dentro do contêiner são temporárias
- 🔢 **Múltiplas instâncias** — uma imagem pode gerar dezenas de contêineres simultâneos

```
              Imagem: python:3.12-slim
              ┌────────────────────────┐
              │   python + pip + libs  │  (somente-leitura)
              └──────────┬─────────────┘
                         │
          ┌──────────────┼──────────────┐
          │              │              │
          ▼              ▼              ▼
    ┌──────────┐   ┌──────────┐   ┌──────────┐
    │Contêiner │   │Contêiner │   │Contêiner │
    │    #1    │   │    #2    │   │    #3    │
    │(app web) │   │(worker)  │   │(testes)  │
    └──────────┘   └──────────┘   └──────────┘
    Camada R/W     Camada R/W     Camada R/W
```

---

## 📚 O Sistema de Camadas (Layers)

As imagens Docker são construídas em **camadas empilhadas**. Cada instrução no `Dockerfile` cria uma nova camada:

```dockerfile
FROM python:3.12-slim     # Camada 1: SO + Python (~120 MB)
COPY requirements.txt .   # Camada 2: arquivo de dependências (~1 KB)
RUN pip install -r ...    # Camada 3: bibliotecas instaladas (~50 MB)
COPY . .                  # Camada 4: código da aplicação (~500 KB)
```

```
┌─────────────────────────────┐
│  Camada 4: Código (COPY .)  │  ← Muda frequentemente
├─────────────────────────────┤
│  Camada 3: pip install      │  ← Muda quando dependências mudam
├─────────────────────────────┤
│  Camada 2: requirements.txt │  ← Muda raramente
├─────────────────────────────┤
│  Camada 1: python:3.12-slim │  ← Quase nunca muda
└─────────────────────────────┘
```

### Por que isso importa?

1. **Cache inteligente:** O Docker reutiliza camadas que não mudaram. Se você alterou apenas o código (`COPY . .`), as camadas de dependências são reaproveitadas — o build é instantâneo.

2. **Compartilhamento:** Se 10 imagens usam `python:3.12-slim` como base, essa camada existe **uma única vez** no disco.

3. **Tamanho eficiente:** Ao fazer `docker pull`, apenas camadas que você ainda não tem são baixadas.

> ⚠️ **Dica de performance:** Sempre copie os arquivos que mudam **menos** primeiro (ex: `requirements.txt`) e os que mudam **mais** por último (ex: código-fonte). Isso maximiza o aproveitamento do cache.

---

## 🏪 Docker Hub e Registros

O **Docker Hub** ([hub.docker.com](https://hub.docker.com)) é o "GitHub das imagens Docker" — um registro público onde qualquer pessoa pode publicar e baixar imagens.

### Imagens Oficiais

O Docker Hub mantém imagens **oficiais** (curadas e mantidas pela Docker Inc. ou pelos autores do software):

| Imagem | Descrição | Exemplo de uso |
|---|---|---|
| `python` | Runtime Python | `docker run python:3.12-slim python -c "print('Hello')"` |
| `node` | Runtime Node.js | `docker run node:20-alpine node -e "console.log('Hi')"` |
| `postgres` | Banco de dados PostgreSQL | `docker run -e POSTGRES_PASSWORD=x postgres:16` |
| `nginx` | Servidor web/proxy reverso | `docker run -p 8080:80 nginx:latest` |
| `redis` | Cache/broker de mensagens | `docker run redis:7-alpine` |
| `ubuntu` | Sistema operacional base | `docker run -it ubuntu:24.04 bash` |
| `alpine` | Linux ultra-leve (~5MB) | `docker run alpine:3.20 cat /etc/os-release` |

### Tags (Versões)

Cada imagem possui **tags** que identificam versões específicas:

```
python:3.12          # Python 3.12, imagem completa (~900 MB)
python:3.12-slim     # Python 3.12, sem extras (~150 MB) ✅ Recomendada
python:3.12-alpine   # Python 3.12, Alpine Linux (~50 MB, pode ter incompatibilidades)
python:latest        # Última versão — ⚠️ evite em produção!
```

> 💡 **Recomendação:** Use sempre tags `slim` para Python e `alpine` para Node.js e ferramentas CLI. Evite `latest` — ela é uma tag "flutuante" que muda sem aviso e pode quebrar seu ambiente.

### Nomes Completos de Imagem

O nome completo segue o formato:

```
[registro/][namespace/]nome:tag

Exemplos:
  nginx:latest                    → Docker Hub, namespace oficial, tag latest
  python:3.12-slim                → Docker Hub, namespace oficial, tag 3.12-slim
  myuser/minha-api:1.0            → Docker Hub, namespace pessoal
  ghcr.io/org/app:v2.1            → GitHub Container Registry
  registry.example.com/api:prod   → Registro privado
```

---

## 📝 Resumo

| Conceito | Definição |
|---|---|
| **Docker** | Plataforma para criar, distribuir e executar contêineres |
| **Imagem** | Template imutável e somente-leitura (a "receita") |
| **Contêiner** | Instância em execução de uma imagem (o "bolo pronto") |
| **Camada** | Cada instrução do Dockerfile gera uma camada na imagem |
| **Docker Hub** | Registro público de imagens (como GitHub para código) |
| **Tag** | Rótulo que identifica a versão de uma imagem |

---

**Próximo:** [02 — Comandos Essenciais](02-comandos-essenciais.md) →

# 🐳 Docker Lab

### **Tutorial completo e prático de Docker e Docker Compose**
Do zero ao deploy multi-contêiner — com exemplos funcionais que você pode executar agora.

![Docker](https://img.shields.io/badge/Docker-27.x-2496ED?logo=docker&logoColor=white)
![Docker Compose](https://img.shields.io/badge/Compose-v2-2496ED?logo=docker&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 🎯 O que é este repositório?

Um **laboratório hands-on** para aprender Docker e Docker Compose na prática. Cada conceito é ensinado com:

- 📖 **Documentação rica** — explicações detalhadas com diagramas e analogias
- 🧪 **Labs práticos** — exercícios passo a passo que você executa no terminal
- 💻 **Código funcional** — aplicações Python reais que rodam em contêineres

> **Público-alvo:** Estudantes e profissionais que querem dominar Docker partindo do zero. Não é necessário experiência prévia com contêineres.

---

## ⚡ Quick Start (3 minutos)

Se você já tem Docker instalado, pode começar imediatamente:

```bash
# 1. Clone o repositório
git clone https://github.com/seu-usuario/cdn-docker-lab.git
cd cdn-docker-lab

# 2. Rode seu primeiro contêiner (Nginx)
docker run -d --name hello -p 8080:80 nginx:latest

# 3. Abra no navegador
open http://localhost:8080   # macOS
# ou: xdg-open http://localhost:8080  # Linux

# 4. Limpeza
docker rm -f hello
```

**Parabéns!** 🎉 Você acabou de subir um servidor web profissional com um único comando.

---

## ⚙️ Pré-requisitos

| Requisito | Detalhes |
|---|---|
| **Docker** | [Instalar Docker Desktop](https://docs.docker.com/get-docker/) (Windows/macOS) ou Docker Engine (Linux) |
| **Terminal** | PowerShell (Windows), Terminal.app (macOS) ou bash (Linux) |
| **RAM** | 4 GB livres (8 GB recomendado para Labs 03-04) |
| **Disco** | 5 GB livres para imagens Docker |

Verifique a instalação:
```bash
docker version        # Docker Engine
docker compose version  # Docker Compose v2
```

---

## 🗺️ Mapa de Aprendizagem

O conteúdo está organizado em **documentação conceitual** + **labs práticos**, seguindo uma progressão didática:

### 📖 Documentação

| # | Módulo | Tópicos | Link |
|---|---|---|---|
| 01 | **Fundamentos** | Docker vs VMs, Imagem vs Contêiner, Camadas, Docker Hub | [📖 Ler](docs/01-fundamentos.md) |
| 02 | **Comandos Essenciais** | Cheatsheet completo: imagens, build, contêineres, volumes, redes | [📖 Ler](docs/02-comandos-essenciais.md) |
| 03 | **Dockerfile & .dockerignore** | Instruções, multi-stage build, boas práticas, anti-patterns | [📖 Ler](docs/03-dockerfile-guia.md) |
| 04 | **Volumes e Persistência** | Dados efêmeros, volume nomeado, bind mount, gerenciamento | [📖 Ler](docs/04-volumes-e-persistencia.md) |
| 05 | **Redes Docker** | Bridge, host, none, DNS interno, isolamento entre projetos | [📖 Ler](docs/05-redes.md) |
| 06 | **Docker Compose** | YAML anatomy, comandos, depends_on, healthcheck, profiles | [📖 Ler](docs/06-docker-compose.md) |

### 🧪 Labs Práticos

| # | Lab | Abordagem | O que faz | Tempo | Link |
|---|---|---|---|---|---|
| 01 | **Hello Docker** | **(a)** Imagens prontas | Nginx, Redis, PostgreSQL, Ubuntu — sem modificação | 30 min | [🧪 Ir](labs/lab-01-hello-docker/README.md) |
| 02 | **API Python** | **(b)** Imagem compilada | Dockerfile, build, .dockerignore, healthcheck | 25 min | [🧪 Ir](labs/lab-02-api-python/README.md) |
| 03 | **Compose Fullstack** | **(a+b)** Multi-serviço | API + PostgreSQL + pgAdmin com Docker Compose | 30 min | [🧪 Ir](labs/lab-03-compose-fullstack/README.md) |
| 04 | **Volumes & Redes** | Persistência + Rede | Testar persistência, DNS interno, isolamento | 25 min | [🧪 Ir](labs/lab-04-volumes-e-redes/README.md) |

### 📍 Progressão Sugerida

```
📖 01 Fundamentos ──► 📖 02 Comandos ──► 🧪 Lab 01 (Imagens prontas)
                                              │
📖 03 Dockerfile ◄────────────────────────────┘
        │
        └──► 🧪 Lab 02 (API Python) ──► 📖 06 Compose
                                              │
📖 04 Volumes ◄───────────────────────────────┘
📖 05 Redes                                   │
        │                                      │
        └──────────────► 🧪 Lab 03 (Fullstack) ──► 🧪 Lab 04 (Volumes & Redes)
```

---

## 📂 Estrutura do Repositório

```
cdn-docker-lab/
│
├── 📖 docs/                            # Documentação conceitual
│   ├── 01-fundamentos.md               # Docker vs VMs, Imagem vs Contêiner
│   ├── 02-comandos-essenciais.md       # Cheatsheet de comandos Docker
│   ├── 03-dockerfile-guia.md           # Dockerfile + .dockerignore
│   ├── 04-volumes-e-persistencia.md    # Volumes nomeados e bind mounts
│   ├── 05-redes.md                     # Redes Docker e DNS interno
│   └── 06-docker-compose.md           # Compose: YAML, comandos, patterns
│
├── 🧪 labs/                            # Exercícios práticos
│   ├── lab-01-hello-docker/            # (a) Imagens prontas do Hub
│   │   └── README.md
│   ├── lab-02-api-python/              # (b) Imagem compilada
│   │   ├── app.py
│   │   ├── requirements.txt
│   │   ├── Dockerfile
│   │   ├── .dockerignore
│   │   └── README.md
│   ├── lab-03-compose-fullstack/       # Multi-serviço com Compose
│   │   ├── api/
│   │   │   ├── app.py
│   │   │   ├── requirements.txt
│   │   │   └── Dockerfile
│   │   ├── docker-compose.yml
│   │   └── README.md
│   └── lab-04-volumes-e-redes/         # Persistência + Redes
│       ├── docker-compose.yml
│       └── README.md
│
├── 📋 Dockerfile                       # Modelo de referência (multi-stage)
├── 📋 docker-compose.yml               # Modelo de referência (todos os patterns)
├── 📋 .dockerignore                    # Exemplo comentado
├── 📋 .gitignore
└── 📋 README.md                        # ← Você está aqui
```

---

## 🔑 Conceitos-Chave

| Conceito | Descrição |
| :--- | :--- |
| **🖼️ Imagem** | Template imutável e somente-leitura. Contém tudo para rodar uma aplicação: SO, runtime, libs e código. Criada por `docker build` a partir de um `Dockerfile`. |
| **📦 Contêiner** | Instância em execução de uma imagem. Efêmero por natureza — pode ser criado, parado e destruído a qualquer momento. Criado por `docker run`. |
| **📄 Dockerfile** | Arquivo texto com instruções para construir uma imagem. Cada instrução (`FROM`, `COPY`, `RUN`) cria uma camada no sistema de arquivos. |
| **🚫 .dockerignore** | Exclui arquivos do contexto de build (como `.git`, `node_modules`, `.env`). Semelhante ao `.gitignore`. |
| **💾 Volume** | Mecanismo de persistência que sobrevive à destruição do contêiner. **Volume nomeado** para produção e **Bind mount** para desenvolvimento. |
| **🌐 Rede** | Permite comunicação isolada entre contêineres via DNS interno. Contêineres na mesma rede se encontram **pelo nome** (sem precisar saber IPs). |
| **🐙 Docker Compose** | Orquestra múltiplos contêineres com um único arquivo YAML. Define serviços, redes, volumes e dependências. Um comando para subir tudo: `docker compose up -d`. |

---

## 📝 Cheatsheet Rápido

```bash
# ── Contêineres ──
docker run -d --name app -p 8000:8000 imagem:tag   # Criar e executar
docker ps                                           # Listar em execução
docker ps -a                                        # Listar todos
docker logs -f app                                  # Ver logs (tempo real)
docker exec -it app bash                            # Entrar no contêiner
docker stop app                                     # Parar
docker rm -f app                                    # Remover

# ── Imagens ──
docker build -t nome:tag .                          # Construir
docker images                                       # Listar
docker rmi nome:tag                                 # Remover

# ── Volumes ──
docker volume ls                                    # Listar
docker volume inspect nome                          # Detalhes
docker volume prune                                 # ⚠️ Remover não usados

# ── Redes ──
docker network create minha-rede                    # Criar
docker network ls                                   # Listar
docker network inspect minha-rede                   # Detalhes

# ── Compose ──
docker compose up -d                                # Subir tudo
docker compose up -d --build                        # Subir + rebuild
docker compose down                                 # Parar (mantém volumes)
docker compose down -v                              # ⚠️ Parar + remover volumes
docker compose logs -f [serviço]                    # Logs
docker compose exec serviço bash                    # Entrar em serviço

# ── Limpeza ──
docker system df                                    # Uso de disco
docker system prune -a                              # ⚠️ Limpar tudo sem uso
```

---

## 📚 Referências

- [Docker Documentation — Getting Started](https://docs.docker.com/get-started/)
- [Dockerfile Reference](https://docs.docker.com/reference/dockerfile/)
- [Docker Compose File Reference](https://docs.docker.com/compose/compose-file/)
- [Docker Hub — Official Images](https://hub.docker.com/search?image_filter=official)
- Kane, S. P.; Matthias, K. **Docker: Up & Running**. 3ª ed. O'Reilly Media, 2023.

---

## 📄 Licença

Este material é de uso educacional. Criado para a disciplina de **Ciência de Dados para Negócios** — UFPB.

---

> **🐳 Contêineres são o novo padrão. Domine o Docker e domine o deploy moderno.**

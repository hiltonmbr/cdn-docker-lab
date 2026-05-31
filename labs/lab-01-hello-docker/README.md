# 🧪 Lab 01 — Hello Docker: Imagens Prontas do Hub

> **Objetivo:** Usar imagens oficiais do Docker Hub **sem nenhuma modificação** — apenas baixar e executar. Você aprenderá os comandos fundamentais do ciclo de vida de contêineres.

> **Pré-requisito:** Docker instalado. Verifique com `docker version`.

> **Tempo estimado:** 30 minutos

---

## 📋 O que você vai praticar

- [x] Executar contêineres a partir de imagens oficiais
- [x] Mapear portas para acessar serviços no navegador
- [x] Inspecionar logs e executar comandos dentro de contêineres
- [x] Entender o ciclo de vida: run → stop → start → rm

---

## 🔬 Exercício 1: Nginx — Seu Primeiro Servidor Web

O **Nginx** é um servidor web usado por 34% dos sites da internet. Vamos rodá-lo em um contêiner.

### Passo 1 — Executar o Nginx

```bash
docker run -d --name meu-nginx -p 8080:80 nginx:latest
```

**O que cada flag faz:**

| Flag | Significado |
|---|---|
| `-d` | Roda em background (não trava o terminal) |
| `--name meu-nginx` | Nome amigável para o contêiner |
| `-p 8080:80` | Porta 8080 do seu computador → porta 80 do contêiner |
| `nginx:latest` | Imagem oficial do Nginx |

### Passo 2 — Verificar

```bash
# Ver contêineres em execução
docker ps
```

Saída esperada:
```
CONTAINER ID   IMAGE          STATUS         PORTS                  NAMES
a1b2c3d4e5f6   nginx:latest   Up 5 seconds   0.0.0.0:8080->80/tcp   meu-nginx
```

### Passo 3 — Acessar no navegador

Abra: **http://localhost:8080**

Você verá a página padrão do Nginx: **"Welcome to nginx!"** 🎉

### Passo 4 — Explorar

```bash
# Ver os logs do servidor
docker logs meu-nginx

# Ver logs em tempo real (Ctrl+C para sair)
docker logs -f meu-nginx

# Entrar no contêiner
docker exec -it meu-nginx bash

# Dentro do contêiner, ver a página HTML servida:
cat /usr/share/nginx/html/index.html

# Sair do contêiner
exit
```

### Passo 5 — Ciclo de vida

```bash
# Parar o contêiner
docker stop meu-nginx

# Verificar: http://localhost:8080 agora mostra erro de conexão

# Iniciar novamente
docker start meu-nginx

# http://localhost:8080 volta a funcionar!

# Limpar: parar e remover
docker rm -f meu-nginx
```

> 💡 **Reflexão:** Você acabou de subir um servidor web profissional com UM comando. Sem instalar Nginx, sem configurar. Isso é o poder do Docker.

---

## 🔬 Exercício 2: Redis — Cache em Memória

O **Redis** é um banco de dados em memória usado como cache e broker de mensagens. Vamos interagir com ele via terminal.

### Passo 1 — Subir o Redis

```bash
docker run -d --name meu-redis -p 6379:6379 redis:7-alpine
```

> 💡 Note que usamos `redis:7-alpine` — a variante Alpine é muito menor (~30 MB vs ~130 MB).

### Passo 2 — Interagir via CLI

```bash
# Abrir o cliente Redis dentro do contêiner
docker exec -it meu-redis redis-cli
```

### Passo 3 — Brincar com Redis

Dentro do `redis-cli`:

```redis
# Armazenar um valor
SET nome "Docker Lab"
# → OK

# Recuperar o valor
GET nome
# → "Docker Lab"

# Armazenar com expiração (10 segundos)
SET temporario "Vou sumir!" EX 10
GET temporario
# → "Vou sumir!"

# Espere 10 segundos...
GET temporario
# → (nil) — expirou!

# Ver todas as chaves
KEYS *
# → 1) "nome"

# Sair do redis-cli
QUIT
```

### Passo 4 — Limpar

```bash
docker rm -f meu-redis
```

> 🧪 **Experimente:** Pare o contêiner (`docker stop`), inicie novamente (`docker start`) e verifique se os dados do Redis ainda estão lá. Depois remova (`docker rm -f`), crie um novo contêiner e verifique novamente. O que aconteceu?

---

## 🔬 Exercício 3: PostgreSQL — Banco de Dados Relacional

O **PostgreSQL** é o banco de dados open-source mais avançado do mundo. Vamos rodá-lo e criar uma tabela.

### Passo 1 — Subir o PostgreSQL

```bash
docker run -d \
  --name meu-postgres \
  -e POSTGRES_PASSWORD=segredo \
  -e POSTGRES_DB=escola \
  -p 5432:5432 \
  postgres:16
```

**Novas flags:**

| Flag | Significado |
|---|---|
| `-e POSTGRES_PASSWORD=segredo` | Define a senha do superusuário |
| `-e POSTGRES_DB=escola` | Cria automaticamente um banco com esse nome |

### Passo 2 — Conectar ao banco

```bash
# Abrir o cliente psql dentro do contêiner
docker exec -it meu-postgres psql -U postgres -d escola
```

### Passo 3 — Criar tabela e inserir dados

Dentro do `psql`:

```sql
-- Criar tabela
CREATE TABLE alunos (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    nota DECIMAL(4,2)
);

-- Inserir dados
INSERT INTO alunos (nome, email, nota) VALUES
    ('Maria Silva', 'maria@email.com', 9.5),
    ('João Santos', 'joao@email.com', 8.7),
    ('Ana Oliveira', 'ana@email.com', 10.0);

-- Consultar
SELECT * FROM alunos;

-- Saída esperada:
--  id |     nome     |      email       | nota
-- ----+--------------+------------------+-------
--   1 | Maria Silva  | maria@email.com  |  9.50
--   2 | João Santos  | joao@email.com   |  8.70
--   3 | Ana Oliveira | ana@email.com    | 10.00

-- Sair do psql
\q
```

### Passo 4 — Teste de efemericidade

```bash
# Remover o contêiner
docker rm -f meu-postgres

# Criar um novo contêiner com a mesma imagem
docker run -d \
  --name meu-postgres-2 \
  -e POSTGRES_PASSWORD=segredo \
  -e POSTGRES_DB=escola \
  -p 5432:5432 \
  postgres:16

# Conectar e verificar
docker exec -it meu-postgres-2 psql -U postgres -d escola \
  -c "SELECT * FROM alunos;"
# → ERROR: relation "alunos" does not exist ❌
```

> ⚠️ **Conclusão:** Os dados foram perdidos! O contêiner antigo foi destruído e um novo foi criado do zero. No [Lab 04](../lab-04-volumes-e-redes/README.md) veremos como resolver isso com **volumes**.

### Limpar

```bash
docker rm -f meu-postgres-2
```

---

## 🔬 Exercício 4: Ubuntu Interativo

Até agora rodamos serviços em background (`-d`). Agora vamos usar o modo **interativo** (`-it`) para explorar um contêiner como se fosse uma máquina virtual leve.

### Passo 1 — Entrar no Ubuntu

```bash
docker run -it --name meu-ubuntu ubuntu:24.04 bash
```

Você está **dentro** do contêiner! O prompt mudou para algo como `root@a1b2c3d4e5f6:/#`.

### Passo 2 — Explorar e instalar programas

```bash
# Ver informações do sistema
cat /etc/os-release

# Atualizar e instalar o curl
apt update && apt install -y curl

# Fazer uma requisição HTTP
curl https://httpbin.org/ip
# → { "origin": "200.xxx.xxx.xxx" }

# Instalar o cowsay (só diversão 🐄)
apt install -y cowsay
/usr/games/cowsay "Docker é demais!"

# Sair do contêiner
exit
```

### Passo 3 — Testar persistência do contêiner

```bash
# O contêiner parou ao sair. Verificar:
docker ps -a | grep meu-ubuntu
# → STATUS: Exited

# Iniciar novamente no modo interativo
docker start -ai meu-ubuntu

# O curl ainda está instalado? 🤔
curl --version
# → SIM! ✅ Porque o contêiner (e sua camada de escrita) foram preservados.

exit
```

### Passo 4 — Testar persistência da IMAGEM

```bash
# Remover o contêiner
docker rm meu-ubuntu

# Criar um NOVO contêiner com a mesma imagem
docker run -it --name meu-ubuntu-2 ubuntu:24.04 bash

# O curl está instalado?
curl --version
# → NÃO! ❌ "bash: curl: command not found"
# Porque a IMAGEM é imutável — o curl foi instalado na camada de escrita
# do contêiner antigo, que foi destruído.

exit
docker rm meu-ubuntu-2
```

> 💡 **Lição fundamental:** Modificações feitas **dentro** de um contêiner são temporárias. Para torná-las permanentes, você precisa criar uma **imagem customizada** com `Dockerfile` — que é o tema do [Lab 02](../lab-02-api-python/README.md)!

---

## 🧹 Limpeza Final

```bash
# Remover todos os contêineres criados neste lab
docker rm -f meu-nginx meu-redis meu-postgres meu-postgres-2 meu-ubuntu meu-ubuntu-2 2>/dev/null

# Verificar que tudo foi limpo
docker ps -a

# (Opcional) Remover as imagens baixadas
docker rmi nginx:latest redis:7-alpine postgres:16 ubuntu:24.04
```

---

## ✅ O que aprendemos

| Conceito | Comando |
|---|---|
| Rodar contêiner em background | `docker run -d --name X -p host:ctn imagem` |
| Rodar interativamente | `docker run -it --name X imagem bash` |
| Variáveis de ambiente | `-e CHAVE=valor` |
| Ver contêineres | `docker ps` / `docker ps -a` |
| Ver logs | `docker logs [-f] nome` |
| Entrar no contêiner | `docker exec -it nome bash` |
| Ciclo de vida | `stop` → `start` → `rm` |
| Dados são efêmeros | `rm` + novo contêiner = dados perdidos |

---

**Próximo:** [Lab 02 — API Python com Dockerfile](../lab-02-api-python/README.md) →

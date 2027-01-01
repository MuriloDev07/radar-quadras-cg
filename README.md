<div id="top" align="center">

# 🏀⚽ Radar de Quadras — Campina Grande

[![Backend CI](https://img.shields.io/github/actions/workflow/status/MuriloDev07/radar-quadras-cg/backend-ci.yml?style=for-the-badge&logo=githubactions&logoColor=white&label=Backend%20CI)](https://github.com/MuriloDev07/radar-quadras-cg/actions/workflows/backend-ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-7-DC382D?style=for-the-badge&logo=redis&logoColor=white)
![RabbitMQ](https://img.shields.io/badge/RabbitMQ-3.13-FF6600?style=for-the-badge&logo=rabbitmq&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-100%25%20Coverage-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![Ruff](https://img.shields.io/badge/Ruff-Pre--commit-D7FF64?style=for-the-badge&logo=ruff&logoColor=black)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Leaflet](https://img.shields.io/badge/Leaflet.js-Interactive%20Map-199900?style=for-the-badge&logo=leaflet&logoColor=white)

**🇺🇸 [English](#-english) • 🇧🇷 [Português](#-português)**

</div>

---

## 🇺🇸 English

### 🎯 Overview & The Problem

**Radar de Quadras e Peladas — Campina Grande** is a collaborative, *mobile-first* web application built to monitor real-time availability, crowd occupancy, and infrastructure conditions of public and community sports courts across **Campina Grande, PB (Brazil)**.

Recreational basketball, futsal, and volleyball players frequently waste time traveling to public courts without knowing whether the court is free, overcrowded, unlit at night, or closed for maintenance. This platform solves that problem through lightweight, frictionless community check-ins and real-time condition reports.

### 📌 Project Status

* **Back-end (REST API — MVP):** ✅ **Completed** — Full CRUD for courts, 2-hour TTL check-ins, dynamic occupancy calculation, infrastructure reporting workflow, idempotent CLI database seeder, CORS configuration, **Redis robustness layer** (Cache-Aside, cache invalidation, idempotency guards, and rate limiting), and **RabbitMQ async messaging** with a standalone worker.
* **Async Messaging & Worker (`v0.4.0`):** ✅ **Completed** — Decoupled `report.created` event publishing with **DLX/DLQ** fault tolerance (`reports_dlx` / `reports_dlq`), manual `ACK`/`NACK`, persistent messages, and **graceful shutdown** (`threading.Event` + `SIGTERM`/`SIGINT`).
* **Quality, CI & Testing:** ✅ **Completed** — GitHub Actions CI running PostgreSQL 16 + Redis 7 services, automated linting/formatting via **Ruff + `pre-commit`**, and **100% automated test coverage** (`22 passed`).
* **Seed Dataset (Campina Grande Courts):** ✅ **Ready** — Initial dataset with 12 real public sports courts in Campina Grande (`UEPB`, `Parque da Criança`, `Açude Velho`, `Praça da Bandeira`, etc.) and idempotent seeding utility.
* **Front-end (Interactive Leaflet.js Map):** 🚧 **In Progress** — API contracts, consolidated map endpoint (`GET /courts/map`), and handoff integration guide ready for UI binding.

### ✨ Key Features (MVP)

* **Consolidated Map View & Cache-Aside (`GET /courts/map`):** Georeferenced court listing with neighborhood and sport-type filters, delivering coordinates, occupancy status, and active alert counts in a single API call to prevent $N+1$ requests. Cached in **Redis** with normalized keys (`courts:map:{neighborhood}:{sport_type}`), a 60s TTL, and automatic invalidation (`DEL`) on write operations.
* **Idempotency & Concurrency Protection:** Reusable FastAPI dependency (`idempotency_guard`) leveraging `Idempotency-Key` headers and Redis `SET NX EX` to prevent duplicate check-ins and reports (`409 Conflict`).
* **Rate Limiting (Fixed Window):** Reusable FastAPI dependency (`rate_limit`) using Redis `INCR` + `EXPIRE` (`5 req / 60s` per IP) to protect report creation from abuse (`429 Too Many Requests`).
* **Async Report Processing (RabbitMQ & Worker):** Creating a report (`POST /courts/{court_id}/reports`) persists the record and publishes a durable `report.created` event (`delivery_mode=2`) to `reports_queue`. A standalone `worker` container consumes messages with `basic_qos(prefetch_count=1)`, manual `ACK`/`NACK` routing failures to `reports_dlq` via `reports_dlx`, and graceful shutdown on container stop/restart.
* **Frictionless 2-Hour Check-ins:** Players check in with just a nickname and player count (no account registration required). Check-ins automatically expire after **2 hours**, and active duplicate check-ins on the same court are prevented (`409 Conflict`).
* **Real-Time Occupancy Status:** Automatically classifies each court based on active players:
  * `Livre` (Free — `0` active players)
  * `Movimentado` (Busy — `1` to `9` active players)
  * `Lotado` (Full — `10` or more active players)
* **Collaborative Infrastructure Reports:** Community alerts for court issues (`iluminacao`, `estrutura`, `piso`, `acesso`, `outros`) with duplicate open-report protection and resolution tracking (`PATCH /courts/reports/{report_id}/resolve`).

### 🛠️ Tech Stack

* **Back-end:** Python 3.12, FastAPI, SQLAlchemy 2.0, Pydantic v2, Pydantic Settings
* **Database & Cache:** PostgreSQL 16, Redis 7 (`redis.asyncio`)
* **Messaging & Async Worker:** RabbitMQ 3.13 (`management`), Pika
* **Infrastructure & CI/CD:** Docker, Docker Compose, GitHub Actions
* **Quality & Testing:** Pytest (`100%` coverage against isolated PostgreSQL & Redis services), Ruff, `pre-commit`
* **Front-end:** HTML5, CSS3, Vanilla JavaScript (ES6+), Leaflet.js

### 📁 Repository Structure

```text
radar-quadras-cg/
├── .github/
│   └── workflows/
│       └── backend-ci.yml                  # CI pipeline (Ruff + Pytest + Postgres + Redis)
├── .pre-commit-config.yaml                 # Pre-commit hooks (ruff --fix & ruff-format)
├── backend/                                # FastAPI REST API, worker & business logic
│   ├── app/
│   │   ├── api/
│   │   │   ├── courts.py                   # Courts, map, check-in, and report endpoints
│   │   │   └── dependencies.py             # Reusable rate_limit & idempotency_guard
│   │   ├── core/                           # Typed settings (CORS/env), DB & Redis setup
│   │   ├── data/quadras_cg.json            # Real Campina Grande courts dataset
│   │   ├── models/                         # SQLAlchemy 2.0 relational models
│   │   ├── schemas/                        # Pydantic v2 validation & response contracts
│   │   ├── services/
│   │   │   ├── queue.py                    # RabbitMQ producer (DLX/DLQ, persistent msgs)
│   │   │   └── ...                         # Occupancy, TTL expiration, and report services
│   │   ├── main.py                         # FastAPI entrypoint, lifespan & CORSMiddleware
│   │   └── seed.py                         # Idempotent CLI database seeder
│   ├── tests/                              # Automated Pytest suite (100% coverage)
│   │   ├── conftest.py                     # DB transaction rollback & Redis flushdb fixtures
│   │   └── test_redis.py                   # Cache-Aside, invalidation, idempotency & rate limit
│   ├── worker.py                           # Standalone RabbitMQ consumer (graceful shutdown)
│   ├── Dockerfile
│   ├── pyproject.toml                      # uv dependencies (including pika)
│   ├── uv.lock
│   ├── README.md                           # Detailed Back-end architecture documentation
│   └── requirements.txt
├── frontend/                               # Mobile-first Web UI + Leaflet.js map
│   └── README.md                           # Front-end structure & setup guide
├── docs/                                   # Technical docs & API handoff guide
│   └── guia_integracao_frontend.md         # REST contracts & integration guide
├── docker-compose.yml                      # API, Worker, PostgreSQL, Redis & RabbitMQ orchestration
├── .env.example                            # Environment variables template
└── README.md
```

### 🚀 Running Locally

#### Prerequisites
* [Git](https://git-scm.com/)
* [Docker](https://www.docker.com/) & Docker Compose

#### 1. Clone & Configure Environment
```bash
git clone https://github.com/MuriloDev07/radar-quadras-cg.git
cd radar-quadras-cg
cp .env.example .env
```

#### 2. Start Services & Seed Database
```bash
docker compose up -d --build
docker compose exec api python -m app.seed
```
* **API Base URL:** `http://localhost:8000`
* **Interactive Swagger UI:** `http://localhost:8000/docs`
* **Consolidated Map Endpoint:** `http://localhost:8000/courts/map`
* **RabbitMQ Management UI:** `http://localhost:15672` (credentials configured in `.env`)

#### 3. Monitor Async Worker Logs
```bash
docker logs -f radar_quadras_worker
```

#### 4. Run Linter, Pre-commit & Automated Tests
```bash
# Run lint & format checks
pre-commit run --all-files

# Run tests with coverage inside Docker
docker compose exec api pytest -v --cov=app --cov-report=term-missing
```

### 📚 Documentation & Git Workflow

* **Back-end Documentation:** [`backend/README.md`](backend/README.md)
* **Front-end Documentation:** [`frontend/README.md`](frontend/README.md)
* **API Integration & Handoff Guide:** [`docs/guia_integracao_frontend.md`](docs/guia_integracao_frontend.md)
* **Git Workflow:** Feature branches from `main` (`feat/*`, `fix/*`, `docs/*`, `test/*`), Conventional Commits, automated `pre-commit` hooks, and Pull Requests validated via GitHub Actions CI.

<p align="right">(<a href="#top">Back to top</a>)</p>

---

## 🇧🇷 Português

### 🎯 Visão Geral e O Problema

O **Radar de Quadras e Peladas — Campina Grande** é uma aplicação web colaborativa (*mobile-first*) criada para consultar em tempo real a disponibilidade, lotação e condições de infraestrutura de quadras públicas e comunitárias em **Campina Grande - PB**.

Quem joga basquete, futsal ou vôlei de forma recreativa frequentemente perde tempo se deslocando até uma quadra pública sem saber se ela está livre, lotada, com refletores queimados à noite ou interditada. A plataforma resolve esse problema por meio de check-ins rápidos sem burocracia e alertas colaborativos de manutenção.

### 📌 Status do Projeto

* **Back-end (API REST — MVP):** ✅ **Concluído** — CRUD completo de quadras, check-ins temporais de 2h, cálculo dinâmico de lotação, fluxo de alertas de infraestrutura, script CLI idempotente de seed, configuração de CORS, **camada de robustez com Redis** (Cache-Aside, invalidação de cache, idempotência e rate limiting) e **mensageria assíncrona com RabbitMQ**.
* **Mensageria Assíncrona & Worker (`v0.4.0`):** ✅ **Concluído** — Publicação desacoplada do evento `report.created` com tolerância a falhas via **DLX/DLQ** (`reports_dlx` / `reports_dlq`), `ACK`/`NACK` manual, mensagens persistentes e **graceful shutdown** (`threading.Event` + `SIGTERM`/`SIGINT`).
* **Qualidade, CI e Testes:** ✅ **Concluído** — CI no GitHub Actions com PostgreSQL 16 + Redis 7, lint/formatação automatizados com **Ruff + `pre-commit`** e **100% de cobertura de testes automatizados** (`22 passed`).
* **Base de Dados & Seed (Quadras de CG):** ✅ **Pronto** — Dataset inicial com 12 quadras reais de Campina Grande (`UEPB`, `Parque da Criança`, `Açude Velho`, `Praça da Bandeira`, etc.) e utilitário idempotente de carga.
* **Front-end (Mapa Interativo Leaflet.js):** 🚧 **Em Desenvolvimento** — Contratos da API, endpoint consolidado do mapa (`GET /courts/map`) e guia de integração concluídos para conexão com a interface.

### ✨ Funcionalidades Principais (MVP)

* **Mapa Consolidado e Cache-Aside (`GET /courts/map`):** Listagem georreferenciada com filtros por bairro e modalidade, entregando coordenadas, status de lotação e contagem de alertas abertos em uma única chamada para evitar requisições $N+1$. Armazenado em cache no **Redis** com chaves normalizadas (`courts:map:{neighborhood}:{sport_type}`), TTL de 60s e invalidação automática (`DEL`) após operações de escrita.
* **Idempotência e Proteção contra Concorrência:** *Dependency* reutilizável no FastAPI (`idempotency_guard`) utilizando o header `Idempotency-Key` e `SET NX EX` no Redis para evitar check-ins e reportes duplicados (`409 Conflict`).
* **Rate Limiting (Fixed Window):** *Dependency* reutilizável no FastAPI (`rate_limit`) utilizando `INCR` + `EXPIRE` no Redis (`5 req / 60s` por IP) para proteger a criação de alertas contra abuso (`429 Too Many Requests`).
* **Processamento Assíncrono de Reports (RabbitMQ & Worker):** Ao criar um report (`POST /courts/{court_id}/reports`), a API persiste o registro e publica o evento `report.created` (`delivery_mode=2`) na `reports_queue`. Um container `worker` dedicado consome as mensagens com `basic_qos(prefetch_count=1)`, confirmação manual (`ACK`/`NACK` encaminhando falhas para `reports_dlq` via `reports_dlx`) e encerramento limpo (*graceful shutdown*) ao receber sinais do Docker.
* **Check-in Rápido (Validade de 2 Horas):** Registro de presença informando apenas apelido e quantidade de jogadores (sem necessidade de criar conta). Os check-ins expiram automaticamente após **2 horas** e possuem bloqueio contra duplicidade ativa na mesma quadra (`409 Conflict`).
* **Status de Lotação em Tempo Real:** Classificação automática com base na soma de jogadores ativos:
  * `Livre` (`0` jogadores ativos)
  * `Movimentado` (`1` a `9` jogadores ativos)
  * `Lotado` (`10` ou mais jogadores ativos)
* **Reporte Colaborativo de Condições:** Alertas comunitários sobre problemas na quadra (`iluminacao`, `estrutura`, `piso`, `acesso`, `outros`) com proteção contra alertas abertos duplicados e fluxo para marcar como resolvido (`PATCH /courts/reports/{report_id}/resolve`).

### 🛠️ Stack Tecnológica

* **Back-end:** Python 3.12, FastAPI, SQLAlchemy 2.0, Pydantic v2, Pydantic Settings
* **Banco de Dados & Cache:** PostgreSQL 16, Redis 7 (`redis.asyncio`)
* **Mensageria & Worker:** RabbitMQ 3.13 (`management`), Pika
* **Infraestrutura & CI/CD:** Docker, Docker Compose, GitHub Actions
* **Qualidade & Testes:** Pytest (`100%` de cobertura contra PostgreSQL e Redis isolados), Ruff, `pre-commit`
* **Front-end:** HTML5, CSS3, JavaScript (ES6+), Leaflet.js

### 🚀 Como Rodar Localmente

#### Pré-requisitos
* [Git](https://git-scm.com/)
* [Docker](https://www.docker.com/) e Docker Compose

#### 1. Clonar e Configurar o Ambiente
```bash
git clone https://github.com/MuriloDev07/radar-quadras-cg.git
cd radar-quadras-cg
cp .env.example .env
```

#### 2. Subir os Serviços e Popular o Banco (Seed)
```bash
docker compose up -d --build
docker compose exec api python -m app.seed
```
* **URL Base da API:** `http://localhost:8000`
* **Documentação Interativa (Swagger UI):** `http://localhost:8000/docs`
* **Endpoint Consolidado do Mapa:** `http://localhost:8000/courts/map`
* **Painel de Gerenciamento RabbitMQ:** `http://localhost:15672` (credenciais configuradas no `.env`)

#### 3. Acompanhar os Logs do Worker
```bash
docker logs -f radar_quadras_worker
```

#### 4. Executar Linter, Pre-commit e Testes Automatizados
```bash
# Validar lint e formatação
pre-commit run --all-files

# Executar testes com cobertura dentro do Docker
docker compose exec api pytest -v --cov=app --cov-report=term-missing
```

### 📚 Documentação Específica e Fluxo Git

* **Documentação do Back-end:** [`backend/README.md`](backend/README.md)
* **Documentação do Front-end:** [`frontend/README.md`](frontend/README.md)
* **Guia de Integração e Contratos REST:** [`docs/guia_integracao_frontend.md`](docs/guia_integracao_frontend.md)
* **Fluxo Git:** Branches criadas a partir da `main` (`feat/*`, `fix/*`, `docs/*`, `test/*`), **Conventional Commits**, hooks automáticos de `pre-commit` e **Pull Requests** validados automaticamente pelo GitHub Actions CI.

<p align="right">(<a href="#top">Voltar ao topo</a>)</p>

<div id="top" align="center">

# 🏀⚽ Radar de Quadras e Peladas — Campina Grande

[![Backend CI](https://img.shields.io/github/actions/workflow/status/MuriloDev07/radar-quadras-cg/backend-ci.yml?style=for-the-badge&logo=githubactions&logoColor=white&label=Backend%20CI)](https://github.com/MuriloDev07/radar-quadras-cg/actions/workflows/backend-ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-100%25%20Coverage-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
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

* **Back-end (REST API — MVP):** ✅ **Completed** — Full CRUD for courts, 2-hour TTL check-ins, dynamic occupancy calculation, infrastructure reporting workflow, idempotent CLI database seeder, CORS configuration, GitHub Actions CI, and **100% automated test coverage**.
* **Seed Dataset (Campina Grande Courts):** ✅ **Ready** — Initial dataset with 12 real public sports courts in Campina Grande (`UEPB`, `Parque da Criança`, `Açude Velho`, `Praça da Bandeira`, etc.) and idempotent seeding utility.
* **Front-end (Interactive Leaflet.js Map):** 🚧 **In Progress** — API contracts, consolidated map endpoint (`GET /courts/map`), and handoff integration guide ready for UI binding.

### ✨ Key Features (MVP)

* **Consolidated Map View & Filters:** Georeferenced court listing with neighborhood and sport-type filters, delivering coordinates, occupancy status, and active alert counts in a single API call (`GET /courts/map`) to prevent $N+1$ requests.
* **Frictionless 2-Hour Check-ins:** Players check in with just a nickname and player count (no account registration required). Check-ins automatically expire after **2 hours**, and active duplicate check-ins on the same court are prevented (`409 Conflict`).
* **Real-Time Occupancy Status:** Automatically classifies each court based on active players:
  * `Livre` (Free — `0` active players)
  * `Movimentado` (Busy — `1` to `9` active players)
  * `Lotado` (Full — `10` or more active players)
* **Collaborative Infrastructure Reports:** Community alerts for court issues (`iluminacao`, `estrutura`, `piso`, `acesso`, `outros`) with duplicate open-report protection and resolution tracking (`PATCH /courts/reports/{report_id}/resolve`).

### 🛠️ Tech Stack

* **Back-end:** Python 3.12, FastAPI, SQLAlchemy 2.0, Pydantic v2, Pydantic Settings
* **Database:** PostgreSQL 16
* **Infrastructure & CI/CD:** Docker, Docker Compose, GitHub Actions
* **Quality & Testing:** Pytest (`100%` coverage against isolated PostgreSQL test database), Ruff
* **Front-end:** HTML5, CSS3, Vanilla JavaScript (ES6+), Leaflet.js

### 📁 Repository Structure

```text
radar-quadras-cg/
├── .github/
│   └── workflows/
│       └── backend-ci.yml                  # CI pipeline (Ruff + Pytest + PostgreSQL)
├── backend/                                # FastAPI REST API & business logic
│   ├── app/
│   │   ├── api/courts.py                   # Courts, map, check-in, and report endpoints
│   │   ├── core/                           # Typed settings (CORS/env) & DB session setup
│   │   ├── data/quadras_cg.json            # Real Campina Grande courts dataset
│   │   ├── models/                         # SQLAlchemy 2.0 relational models
│   │   ├── schemas/                        # Pydantic v2 validation & response contracts
│   │   ├── services/                       # Occupancy, TTL expiration, and report services
│   │   ├── main.py                         # FastAPI entrypoint & CORSMiddleware
│   │   └── seed.py                         # Idempotent CLI database seeder
│   ├── tests/                              # Automated Pytest suite (100% coverage)
│   ├── Dockerfile
│   ├── README.md                           # Detailed Back-end architecture documentation
│   └── requirements.txt
├── frontend/                               # Mobile-first Web UI + Leaflet.js map
│   └── README.md                           # Front-end structure & setup guide
├── docs/                                   # Technical docs & API handoff guide
│   └── guia_integracao_frontend.md         # REST contracts & integration guide
├── docker-compose.yml                      # API & PostgreSQL container orchestration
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

#### 3. Run Linter & Automated Tests
```bash
docker compose exec api ruff check .
docker compose exec api pytest -v --cov=app --cov-report=term-missing
```

### 📚 Documentation & Git Workflow

* **Back-end Documentation:** [`backend/README.md`](backend/README.md)
* **Front-end Documentation:** [`frontend/README.md`](frontend/README.md)
* **API Integration & Handoff Guide:** [`docs/guia_integracao_frontend.md`](docs/guia_integracao_frontend.md)
* **Git Workflow:** Feature branches from `main` (`feat/*`, `fix/*`, `docs/*`, `test/*`), Conventional Commits, and Pull Requests validated via GitHub Actions CI.

<p align="right">(<a href="#top">Back to top</a>)</p>

---

## 🇧🇷 Português

### 🎯 Visão Geral e O Problema

O **Radar de Quadras e Peladas — Campina Grande** é uma aplicação web colaborativa (*mobile-first*) criada para consultar em tempo real a disponibilidade, lotação e condições de infraestrutura de quadras públicas e comunitárias em **Campina Grande - PB**.

Quem joga basquete, futsal ou vôlei de forma recreativa frequentemente perde tempo se deslocando até uma quadra pública sem saber se ela está livre, lotada, com refletores queimados à noite ou interditada. A plataforma resolve esse problema por meio de check-ins rápidos sem burocracia e alertas colaborativos de manutenção.

### 📌 Status do Projeto

* **Back-end (API REST — MVP):** ✅ **Concluído** — CRUD completo de quadras, check-ins temporais de 2h, cálculo dinâmico de lotação, fluxo de alertas de infraestrutura, script CLI idempotente de seed, configuração de CORS, CI no GitHub Actions e **100% de cobertura de testes automatizados**.
* **Base de Dados & Seed (Quadras de CG):** ✅ **Pronto** — Dataset inicial com 12 quadras reais de Campina Grande (`UEPB`, `Parque da Criança`, `Açude Velho`, `Praça da Bandeira`, etc.) e utilitário idempotente de carga.
* **Front-end (Mapa Interativo Leaflet.js):** 🚧 **Em Desenvolvimento** — Contratos da API, endpoint consolidado do mapa (`GET /courts/map`) e guia de integração concluídos para conexão com a interface.

### ✨ Funcionalidades Principais (MVP)

* **Mapa Consolidado e Filtros:** Listagem georreferenciada com filtros por bairro e modalidade, entregando coordenadas, status de lotação e contagem de alertas abertos em uma única chamada (`GET /courts/map`) para evitar requisições $N+1$.
* **Check-in Rápido (Validade de 2 Horas):** Registro de presença informando apenas apelido e quantidade de jogadores (sem necessidade de criar conta). Os check-ins expiram automaticamente após **2 horas** e possuem bloqueio contra duplicidade ativa na mesma quadra (`409 Conflict`).
* **Status de Lotação em Tempo Real:** Classificação automática com base na soma de jogadores ativos:
  * `Livre` (`0` jogadores ativos)
  * `Movimentado` (`1` a `9` jogadores ativos)
  * `Lotado` (`10` ou mais jogadores ativos)
* **Reporte Colaborativo de Condições:** Alertas comunitários sobre problemas na quadra (`iluminacao`, `estrutura`, `piso`, `acesso`, `outros`) com proteção contra alertas abertos duplicados e fluxo para marcar como resolvido (`PATCH /courts/reports/{report_id}/resolve`).

### 🛠️ Stack Tecnológica

* **Back-end:** Python 3.12, FastAPI, SQLAlchemy 2.0, Pydantic v2, Pydantic Settings
* **Banco de Dados:** PostgreSQL 16
* **Infraestrutura & CI/CD:** Docker, Docker Compose, GitHub Actions
* **Qualidade & Testes:** Pytest (`100%` de cobertura contra banco PostgreSQL isolado), Ruff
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

#### 3. Executar Linter e Testes Automatizados
```bash
docker compose exec api ruff check .
docker compose exec api pytest -v --cov=app --cov-report=term-missing
```

### 📚 Documentação Específica e Fluxo Git

* **Documentação do Back-end:** [`backend/README.md`](backend/README.md)
* **Documentação do Front-end:** [`frontend/README.md`](frontend/README.md)
* **Guia de Integração e Contratos REST:** [`docs/guia_integracao_frontend.md`](docs/guia_integracao_frontend.md)
* **Fluxo Git:** Branches criadas a partir da `main` (`feat/*`, `fix/*`, `docs/*`, `test/*`), **Conventional Commits** e **Pull Requests** validados automaticamente pelo GitHub Actions CI.

<p align="right">(<a href="#top">Voltar ao topo</a>)</p>
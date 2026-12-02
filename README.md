# 🏀⚽ Radar de Quadras e Peladas — Campina Grande

[![Backend CI](https://github.com/MuriloDev07/radar-quadras-cg/actions/workflows/backend-ci.yml/badge.svg)](https://github.com/MuriloDev07/radar-quadras-cg/actions/workflows/backend-ci.yml)

Aplicação web *mobile-first* para consultar em tempo real a disponibilidade, lotação e condições de quadras públicas e espaços esportivos em Campina Grande - PB.

## 📌 Status do Projeto

* **Back-end (API REST — MVP):** ✅ Concluído (CRUD de quadras, check-ins temporais de 2h, cálculo dinâmico de lotação, alertas de infraestrutura e 100% de cobertura de testes automatizados).
* **Base de Dados & Seed (Quadras de CG):** 🚧 Próxima etapa.
* **Front-end (Mapa Interativo Leaflet.js):** 🚧 Em desenvolvimento.

---

## 🎯 O Problema

Quem joga basquete, futsal ou vôlei de forma recreativa frequentemente perde tempo se deslocando até uma quadra pública sem saber se ela está livre, lotada, com a iluminação queimada ou interditada.

## ✨ Funcionalidades (MVP)

* **Cadastro e Consulta de Quadras:** Registro e listagem de quadras de Campina Grande (entorno da UEPB, Açude Velho, Parque da Criança, bairros, etc.) com filtros por bairro e modalidade, além de proteção contra cadastros duplicados.
* **Check-in Rápido (Sem burocracia):** Registro de presença informando apenas um apelido e a quantidade de jogadores, com expiração automática após **2 horas** e bloqueio contra check-ins ativos duplicados na mesma quadra.
* **Status em Tempo Real:** Classificação automática da quadra baseada na soma de jogadores com check-in ativo:
  * `Livre` (`0` jogadores ativos)
  * `Movimentado` (`1` a `9` jogadores ativos)
  * `Lotado` (`10` ou mais jogadores ativos)
* **Reporte de Condições:** Alerta colaborativo sobre problemas na quadra (`iluminacao`, `estrutura`, `piso`, `acesso`, `outros`) com filtro de alertas em aberto e fluxo para marcar problemas como resolvidos.

---

## 🛠️ Stack Tecnológica

* **Back-end:** Python 3.12, **FastAPI**, **SQLAlchemy 2.0** e **Pydantic v2**
* **Banco de Dados:** **PostgreSQL 16**
* **Infraestrutura & CI/CD:** **Docker**, **Docker Compose** e **GitHub Actions**
* **Qualidade & Testes:** **Pytest** (100% de cobertura com banco PostgreSQL isolado) e **Ruff**
* **Front-end (em construção):** HTML5, CSS3, JavaScript (Vanilla) e **Leaflet.js**

---

## 📁 Estrutura do Repositório

```text
radar-quadras-cg/
├── .github/
│   └── workflows/
│       └── backend-ci.yml          # Pipeline CI (Ruff + Pytest + PostgreSQL)
├── backend/                        # API REST em FastAPI e regras de negócio
│   ├── app/
│   │   ├── api/
│   │   │   └── courts.py           # Endpoints de quadras, check-ins, status e reportes
│   │   ├── core/
│   │   │   ├── config.py           # Variáveis de ambiente tipadas (Pydantic Settings)
│   │   │   └── database.py         # Engine, SessionLocal e injeção de dependência (get_db)
│   │   ├── models/
│   │   │   ├── court.py            # Modelo relacional Court
│   │   │   ├── checkin.py          # Modelo relacional CheckIn (expiração de 2h)
│   │   │   └── report.py           # Modelo relacional Report (alertas de infraestrutura)
│   │   ├── schemas/
│   │   │   ├── court.py            # Contratos Pydantic de Quadras
│   │   │   ├── checkin.py          # Contratos Pydantic de Check-ins e Status
│   │   │   └── report.py           # Contratos Pydantic de Reportes
│   │   ├── services/
│   │   │   ├── checkin_service.py  # Regras de presença ativa e cálculo de lotação
│   │   │   └── report_service.py   # Regras de criação, listagem e resolução de alertas
│   │   └── main.py                 # Inicialização da aplicação FastAPI e rotas base
│   ├── tests/
│   │   ├── conftest.py             # Criação automática de banco *_test e rollback por teste
│   │   ├── test_health.py          # Testes do healthcheck e ciclo de sessão do banco
│   │   ├── test_courts.py          # Testes do CRUD e filtros de quadras
│   │   ├── test_checkins.py        # Testes de lotação, duplicidade e expiração de 2h
│   │   └── test_reports.py         # Testes de criação, listagem e resolução de reportes
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                       # Interface Web Mobile-First + Mapa Leaflet
├── docs/                           # Documentação técnica e levantamentos
├── docker-compose.yml              # Orquestração da API e do PostgreSQL
├── .env.example                    # Modelo de variáveis de ambiente
└── README.md

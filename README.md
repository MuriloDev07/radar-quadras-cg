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
```

## 🔌 Principais Endpoints da API
| Método | Rota | Descrição |
|--------|------|-----------|
| GET | /health | Verifica a saúde da API e o ambiente ativo |
| POST | /courts/ | Cadastra uma nova quadra (retorna `409` se duplicada no mesmo bairro) |
| GET | /courts/ | Lista quadras com filtros opcionais por `neighborhood` e `sport_type` |
| GET | /courts/{court_id} | Retorna os detalhes de uma quadra específica |
| POST | /courts/{court_id}/checkin | Registra presença na quadra com validade de 2 horas |
| GET | /courts/{court_id}/status | Retorna o status atual (`Livre`, `Movimentado` ou `Lotado`) e total de jogadores |
| POST | /courts/{court_id}/reports | Abre um alerta de infraestrutura/manutenção na quadra |
| GET | /courts/{court_id}/reports | Lista alertas em aberto (ou histórico completo com `?include_resolved=true`) |
| PATCH | /courts/reports/{report_id}/resolve | Marca um alerta de infraestrutura como resolvido |

## 🚀 Como rodar o projeto localmente

### Pré-requisitos
* [Git](https://git-scm.com/)
* [Docker](https://www.docker.com/) e Docker Compose (para rodar o Backend e o Banco)
* Navegador web moderno (para rodar o Frontend)

### 1. Clonando o repositório e configurando o ambiente
```bash
git clone [https://github.com/MuriloDev07/radar-quadras-cg.git](https://github.com/MuriloDev07/radar-quadras-cg.git)
cd radar-quadras-cg
cp .env.example .env
```

### 2. Subindo o Back-end e o Banco de Dados
```bash
docker compose up -d --build
```
- API Base: `http://localhost:8000`
- Documentação Interativa (Swagger UI): `http://localhost:8000/docs`

### 3. Executando Linter e Testes Automatizados

Com os containers ativos, rode a suíte completa de testes e cobertura:

```bash
docker compose exec api ruff check .
docker compose exec api pytest -v --cov=app --cov-report=term-missing
```

## 🤝 Fluxo de Contribuição (Git)

Para manter o código organizado, seguimos o fluxo abaixo:
1. Nunca faça commits diretamente na branch `main`.
2. Crie uma branch a partir da `main` para cada tarefa:
   - `feat/nome-da-funcionalidade` (novas funcionalidades)
   - `fix/nome-do-ajuste` (correções de bugs)
   - `docs/nome-da-documentacao` (alterações em documentos/dados)
3. Abra um **Pull Request (PR)** para revisão antes de realizar o merge na `main`.

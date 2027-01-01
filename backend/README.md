<div id="top" align="center">

# ⚙️ Back-end — Radar de Quadras CG API

**🇺🇸 [English](#-english) • 🇧🇷 [Português](#-português)**

</div>

---

## 🇺🇸 English

RESTful API built with **Python 3.12**, **FastAPI**, **SQLAlchemy 2.0**, **Pydantic v2**, **PostgreSQL 16**, **Redis 7**, and **RabbitMQ 3.13** for sports court management, temporal check-in tracking, and asynchronous collaborative infrastructure monitoring in Campina Grande - PB (Brazil).

### 🏗️ Layered Architecture

The project follows a clear separation of concerns to improve maintainability, resilience, and testability:

* **`app/core/`**:
  * `config.py`: Typed environment variable management via `pydantic-settings` (`DATABASE_URL`, `REDIS_URL`, `RABBITMQ_URL`, `ENVIRONMENT`, `CORS_ORIGINS`).
  * `database.py`: SQLAlchemy `Engine`, `SessionLocal`, declarative base, and `get_db` dependency injection.
  * `redis.py`: Asynchronous Redis client (`redis.asyncio`) and connection lifecycle management.
* **`app/models/`**:
  * `court.py` (`Court`): Main entity storing geographic coordinates, sport type, roofing status, and cascade deletion (`cascade="all, delete-orphan"`).
  * `checkin.py` (`CheckIn`): Temporal presence records linked to courts with timezone-aware timestamps (`created_at` and `expires_at`).
  * `report.py` (`Report`): Community maintenance alerts with indexed categorization (`String(40)`) and boolean resolution tracking (`is_resolved`).
* **`app/schemas/`**:
  * Strict input validation and serialization contracts (`CourtCreate`, `CourtResponse`, `CourtMapResponse`, `CheckInCreate`, `CourtStatusResponse`, `ReportCreate`, `ReportResponse`).
* **`app/services/`**:
  * `checkin_service.py`: Check-in business rules (2-hour active window, `409 Conflict` duplicate nickname guard on the same court, and dynamic occupancy calculation).
  * `report_service.py`: Alert submission with duplicate open-report prevention (`409 Conflict`), pending/resolved filtering, and status updates.
  * `queue.py` (`publish_report_created`): RabbitMQ producer using `pika`, idempotent **DLX/DLQ** topology declaration (`reports_dlx`, `reports_dlq`, and `reports_queue`), persistent messages (`delivery_mode=2`), and safe connection cleanup via `try/finally`.
* **`app/api/`**:
  * `courts.py`: HTTP layer responsible for parameter validation, semantic status codes (`200`, `201`, `404`, `409`, `422`, `429`), **Cache-Aside** on `/courts/map` (with `DEL` invalidation on writes), and triggering `report.created` events after database commit.
  * `dependencies.py`: Reusable Redis-backed dependencies: `idempotency_guard` (`Idempotency-Key` header via `SET NX EX`) and `rate_limit` (fixed window via `INCR` + `EXPIRE`).
* **`worker.py`**:
  * Standalone consumer process (run in a dedicated container via `python -u worker.py`). Consumes `reports_queue` with `basic_qos(prefetch_count=1)`, manual **ACK/NACK** (routing failures to `reports_dlq` with `requeue=False`), and **graceful shutdown** using `threading.Event` + `SIGTERM`/`SIGINT` signal handlers.
* **`app/seed.py` & `app/data/quadras_cg.json`**:
  * Idempotent initial dataset loader with Pydantic validation and case-insensitive duplicate checks on `(name, neighborhood)`.

### 🔌 API Endpoints

| Method | Route | Success Status | Description |
| :--- | :--- | :---: | :--- |
| `GET` | `/health` | `200` | Application healthcheck and active environment |
| `POST` | `/courts/` | `201` | Register a new court (`409` if duplicate in the same neighborhood) |
| `GET` | `/courts/` | `200` | List courts with optional filters (`neighborhood`, `sport_type`) |
| `GET` | `/courts/map` | `200` | Consolidated map endpoint with **Redis Cache-Aside** (60s TTL) |
| `GET` | `/courts/{court_id}` | `200` | Get details of a specific court (`404` if not found) |
| `POST` | `/courts/{court_id}/checkin` | `201` | Register 2-hour presence (`409` duplicate/idempotency conflict) |
| `GET` | `/courts/{court_id}/status` | `200` | Compute real-time occupancy (`Livre`, `Movimentado`, or `Lotado`) |
| `POST` | `/courts/{court_id}/reports` | `201` | Create alert (`429` rate limit, `409` duplicate) and publish `report.created` to RabbitMQ |
| `GET` | `/courts/{court_id}/reports` | `200` | List open alerts (or full history via `?include_resolved=true`) |
| `PATCH` | `/courts/reports/{report_id}/resolve` | `200` | Mark an infrastructure alert as resolved |

### 🐇 Async Messaging & Worker

To monitor event consumption in real time:

```bash
# Start RabbitMQ and worker along with the stack
docker compose up -d --build

# Follow worker logs in real time (unbuffered output via python -u)
docker logs -f radar_quadras_worker
```

* **RabbitMQ Management UI:** `http://localhost:15672` (credentials configured in `.env`).
* **Queues created automatically:** `reports_queue` (main, durable) and `reports_dlq` (Dead Letter Queue bound to `reports_dlx`).

### 🧪 Quality, Tests & CI

The test suite runs against an isolated **real PostgreSQL** database (`*_test`) and **Redis**, with transactional rollbacks and `flushdb` between tests configured in `tests/conftest.py`:

```bash
# Check lint and formatting with Ruff
docker compose exec api ruff check .

# Run full test suite with coverage report
docker compose exec api pytest -v --cov=app --cov-report=term-missing
```

* **Current coverage:** `100%` across all `app/` modules.
* **Automated CI:** Triggered on every *push* and *Pull Request* via `.github/workflows/backend-ci.yml`.

### 🌱 Database Seeding

To populate or update the database with the courts in `app/data/quadras_cg.json`:

```bash
docker compose exec api python -m app.seed
```

<p align="right">(<a href="#top">Back to top</a>)</p>

---

## 🇧🇷 Português

API RESTful desenvolvida em **Python 3.12** com **FastAPI**, **SQLAlchemy 2.0**, **Pydantic v2**, **PostgreSQL 16**, **Redis 7** e **RabbitMQ 3.13** para gerenciamento de quadras esportivas, controle temporal de check-ins e monitoramento colaborativo assíncrono de infraestrutura em Campina Grande - PB.

### 🏗️ Arquitetura em Camadas

O projeto segue separação clara de responsabilidades para facilitar manutenção, resiliência e testabilidade:

* **`app/core/`**:
  * `config.py`: Gerenciamento tipado de variáveis de ambiente via `pydantic-settings` (`DATABASE_URL`, `REDIS_URL`, `RABBITMQ_URL`, `ENVIRONMENT`, `CORS_ORIGINS`).
  * `database.py`: Configuração do `Engine`, `SessionLocal`, base declarativa e injeção de dependência `get_db`.
  * `redis.py`: Cliente assíncrono do Redis (`redis.asyncio`) e ciclo de vida da conexão.
* **`app/models/`**:
  * `court.py` (`Court`): Entidade principal com coordenadas geográficas, modalidade, cobertura e exclusão em cascata (`cascade="all, delete-orphan"`).
  * `checkin.py` (`CheckIn`): Registros temporais de presença vinculados à quadra com timestamps timezone-aware (`created_at` e `expires_at`).
  * `report.py` (`Report`): Alertas comunitários de manutenção com categorização indexada (`String(40)`) e controle booleano de resolução (`is_resolved`).
* **`app/schemas/`**:
  * Contratos rigorosos de entrada e serialização (`CourtCreate`, `CourtResponse`, `CourtMapResponse`, `CheckInCreate`, `CourtStatusResponse`, `ReportCreate`, `ReportResponse`).
* **`app/services/`**:
  * `checkin_service.py`: Regras de negócio de check-in (janela ativa de 2 horas, bloqueio `409 Conflict` para apelido duplicado ativo na mesma quadra e cálculo dinâmico de lotação).
  * `report_service.py`: Submissão de alertas com prevenção de duplicidade em aberto (`409 Conflict`), filtragem de pendentes/resolvidos e atualização de status.
  * `queue.py` (`publish_report_created`): Producer RabbitMQ com `pika`, declaração idempotente da topologia **DLX/DLQ** (`reports_dlx`, `reports_dlq` e `reports_queue`), mensagens persistentes (`delivery_mode=2`) e fechamento seguro em `try/finally`.
* **`app/api/`**:
  * `courts.py`: Camada HTTP responsável por validação de parâmetros, status codes semânticos (`200`, `201`, `404`, `409`, `422`, `429`), cache-aside em `/courts/map` (com invalidação `DEL` nas escritas) e disparo do evento `report.created` após o commit.
  * `dependencies.py`: *Dependencies* reutilizáveis com Redis: `idempotency_guard` (header `Idempotency-Key` com `SET NX EX`) e `rate_limit` (janela fixa com `INCR` + `EXPIRE`).
* **`worker.py`**:
  * Processo consumidor independente (executado em container dedicado via `python -u worker.py`). Consome `reports_queue` com `basic_qos(prefetch_count=1)`, **ACK/NACK manual** (encaminhando falhas para `reports_dlq` com `requeue=False`) e **graceful shutdown** usando `threading.Event` + handlers de `SIGTERM`/`SIGINT`.
* **`app/seed.py` & `app/data/quadras_cg.json`**:
  * Carga inicial idempotente com validação Pydantic e verificação case-insensitive de duplicidade por `(name, neighborhood)`.

### 🔌 Endpoints da API

| Método | Rota | Status Sucesso | Descrição |
| :--- | :--- | :---: | :--- |
| `GET` | `/health` | `200` | Healthcheck da aplicação e ambiente ativo |
| `POST` | `/courts/` | `201` | Cadastra nova quadra (`409` se duplicada no mesmo bairro) |
| `GET` | `/courts/` | `200` | Lista quadras com filtros opcionais (`neighborhood`, `sport_type`) |
| `GET` | `/courts/map` | `200` | Endpoint consolidado para o mapa com **Cache-Aside no Redis** (TTL 60s) |
| `GET` | `/courts/{court_id}` | `200` | Detalhes de uma quadra específica (`404` se inexistente) |
| `POST` | `/courts/{court_id}/checkin` | `201` | Registra presença por 2h (`409` duplicidade/idempotência) |
| `GET` | `/courts/{court_id}/status` | `200` | Calcula lotação momentânea (`Livre`, `Movimentado` ou `Lotado`) |
| `POST` | `/courts/{court_id}/reports` | `201` | Cria alerta (`429` rate limit, `409` duplicidade) e publica `report.created` no RabbitMQ |
| `GET` | `/courts/{court_id}/reports` | `200` | Lista alertas em aberto (ou histórico via `?include_resolved=true`) |
| `PATCH` | `/courts/reports/{report_id}/resolve` | `200` | Marca um alerta de infraestrutura como resolvido |

### 🐇 Mensageria Assíncrona & Worker

Para acompanhar o consumo de eventos em tempo real:

```bash
# Subir RabbitMQ e worker junto com a stack
docker compose up -d --build

# Acompanhar os logs do worker (saída sem buffer com python -u)
docker logs -f radar_quadras_worker
```

* **Painel RabbitMQ Management:** `http://localhost:15672` (credenciais configuradas via `.env`).
* **Filas criadas automaticamente:** `reports_queue` (principal, durável) e `reports_dlq` (Dead Letter Queue vinculada à `reports_dlx`).

### 🧪 Qualidade, Testes e CI

A suíte de testes roda contra **PostgreSQL real isolado** (`*_test`) e **Redis**, com rollback transacional e `flushdb` entre testes em `tests/conftest.py`:

```bash
# Verificar lint e formatação com Ruff
docker compose exec api ruff check .

# Rodar suíte completa de testes com relatório de cobertura
docker compose exec api pytest -v --cov=app --cov-report=term-missing
```

* **Cobertura atual:** `100%` em todos os módulos de `app/`.
* **CI Automatizado:** Executado a cada *push* e *Pull Request* via `.github/workflows/backend-ci.yml`.

### 🌱 Carga Inicial de Dados (Seed)

Para popular ou atualizar o banco com as quadras cadastradas em `app/data/quadras_cg.json`:

```bash
docker compose exec api python -m app.seed
```

<p align="right">(<a href="#top">Voltar ao topo</a>)</p>

# ⚙️ Back-end — Radar de Quadras CG API

API RESTful desenvolvida em **Python 3.12** com **FastAPI**, **SQLAlchemy 2.0**, **Pydantic v2** e **PostgreSQL 16** para gerenciamento de quadras esportivas, controle temporal de check-ins e monitoramento colaborativo de infraestrutura em Campina Grande - PB.

---

## 🏗️ Arquitetura em Camadas

O projeto segue separação clara de responsabilidades para facilitar manutenção e testabilidade:

* **`app/core/`**:
  * `config.py`: Gerenciamento tipado de variáveis de ambiente via `pydantic-settings` (`DATABASE_URL`, `ENVIRONMENT`, `CORS_ORIGINS`).
  * `database.py`: Configuração do `Engine`, `SessionLocal`, base declarativa e injeção de dependência `get_db`.
* **`app/models/`**:
  * `court.py` (`Court`): Entidade principal com coordenadas geográficas, modalidade, cobertura e exclusão em cascata (`cascade="all, delete-orphan"`).
  * `checkin.py` (`CheckIn`): Registros temporais de presença vinculados à quadra com timestamps timezone-aware (`created_at` e `expires_at`).
  * `report.py` (`Report`): Alertas comunitários de manutenção com categorização indexada e controle booleano de resolução (`is_resolved`).
* **`app/schemas/`**:
  * Contratos rigorosos de entrada e serialização (`CourtCreate`, `CourtResponse`, `CourtMapResponse`, `CheckInCreate`, `CourtStatusResponse`, `ReportCreate`, `ReportResponse`).
* **`app/services/`**:
  * `checkin_service.py`: Regras de negócio de check-in (janela ativa de 2 horas, bloqueio `409 Conflict` para apelido duplicado ativo na mesma quadra e cálculo dinâmico de lotação).
  * `report_service.py`: Submissão de alertas com prevenção de duplicidade em aberto (`409 Conflict`), filtragem de pendentes/resolvidos e atualização de status.
* **`app/api/courts.py`**:
  * Camada HTTP responsável por validação de parâmetros, status codes semânticos (`200`, `201`, `404`, `409`, `422`) e orquestração dos serviços.
* **`app/seed.py` & `app/data/quadras_cg.json`**:
  * Carga inicial idempotente com validação Pydantic e verificação case-insensitive de duplicidade por `(name, neighborhood)`.

---

## 🔌 Endpoints da API

| Método | Rota | Status Sucesso | Descrição |
| :--- | :--- | :---: | :--- |
| `GET` | `/health` | `200` | Healthcheck da aplicação e ambiente ativo |
| `POST` | `/courts/` | `201` | Cadastra nova quadra (`409` se duplicada no mesmo bairro) |
| `GET` | `/courts/` | `200` | Lista quadras com filtros opcionais (`neighborhood`, `sport_type`) |
| `GET` | `/courts/map` | `200` | Endpoint consolidado para o mapa (dados + status + contagem de alertas) |
| `GET` | `/courts/{court_id}` | `200` | Detalhes de uma quadra específica (`404` se inexistente) |
| `POST` | `/courts/{court_id}/checkin` | `201` | Registra presença por 2 horas (`409` se apelido já ativo na quadra) |
| `GET` | `/courts/{court_id}/status` | `200` | Calcula lotação momentânea (`Livre`, `Movimentado` ou `Lotado`) |
| `POST` | `/courts/{court_id}/reports` | `201` | Cria alerta de infraestrutura (`409` se alerta idêntico já em aberto) |
| `GET` | `/courts/{court_id}/reports` | `200` | Lista alertas em aberto (ou histórico completo via `?include_resolved=true`) |
| `PATCH` | `/courts/reports/{report_id}/resolve` | `200` | Marca um alerta de infraestrutura como resolvido |

---

## 🧪 Qualidade, Testes e CI

A suíte de testes roda contra um banco **PostgreSQL real isolado** (`*_test`) criado automaticamente em `tests/conftest.py`, com rollback transacional após cada teste:

```bash
# Verificar lint e formatação com Ruff
docker compose exec api ruff check .

# Rodar suíte completa de testes com relatório de cobertura
docker compose exec api pytest -v --cov=app --cov-report=term-missing
```

* **Cobertura atual:** `100%` em todos os módulos de `app/`.
* **CI Automatizado:** Executado a cada *push* e *Pull Request* via `.github/workflows/backend-ci.yml`.

---

## 🌱 Carga Inicial de Dados (Seed)

Para popular ou atualizar o banco com as quadras cadastradas em `app/data/quadras_cg.json`:

```bash
docker compose exec api python -m app.seed
```
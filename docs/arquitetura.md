# 🏛️ Arquitetura do Sistema — Radar de Quadras CG

Este documento descreve as decisões técnicas, a modelagem de dados, os contratos da API e o fluxo de funcionamento do MVP.

---

## 1. Visão Geral

O sistema adota uma arquitetura **Cliente-Servidor desacoplada** organizada em um **Monorepo**:

```text
[ Frontend (HTML/JS + Leaflet) ]
               │
               │ HTTP / JSON (REST API + Polling a cada 45s)
               ▼
[ Backend (FastAPI / Python) ]
               │
               │ SQLAlchemy ORM
               ▼
[ Banco de Dados (PostgreSQL) ]
```

### Decisões Arquiteturais do MVP
1. **Simplicidade no Frontend:** Utilização de HTML, CSS e JavaScript puro com Leaflet.js via CDN para reduzir a curva de aprendizado inicial e permitir entregas visuais rápidas sem necessidade de build steps complexos.
2. **Documentação Automática:** O FastAPI gera automaticamente a interface OpenAPI (`/docs`), servindo como contrato vivo entre o desenvolvimento do backend e do frontend.
3. **Geolocalização Pragmática:** Coordenadas armazenadas como `FLOAT` (`latitude` e `longitude`) no PostgreSQL, dispensando a extensão PostGIS no MVP, já que o catálogo inicial de quadras de Campina Grande é enxuto.
4. **Atualização via Polling Leve:** O cliente consulta o endpoint de listagem periodicamente (a cada 45 segundos) para atualizar o status das quadras, evitando a complexidade de gerenciamento de conexões WebSockets na primeira versão.
5. **Sessão Anônima:** Para evitar fricção no uso, não há cadastro de usuário. O navegador gera um identificador único (`session_token`) salvo no `localStorage` para controle básico de rate limit e identificação de check-ins.

---

## 2. Modelagem do Banco de Dados

### Tabela: `courts` (Quadras)
Armazena os dados cadastrais e geográficos das quadras.

| Coluna | Tipo | Descrição |
| :--- | :--- | :--- |
| `id` | `SERIAL / UUID` (PK) | Identificador único da quadra |
| `name` | `VARCHAR(120)` | Nome popular da quadra (ex: *Quadra do Açude Velho*) |
| `neighborhood` | `VARCHAR(80)` | Bairro (ex: *Centro*, *Bodocongó*, *Catolé*) |
| `sport_types` | `VARCHAR(100)` | Modalidades suportadas (ex: `basquete,futsal,volei`) |
| `latitude` | `FLOAT` | Coordenada geográfica (Latitude) |
| `longitude` | `FLOAT` | Coordenada geográfica (Longitude) |
| `is_covered` | `BOOLEAN` | Indica se a quadra possui cobertura |
| `created_at` | `TIMESTAMP` | Data de criação do registro |

### Tabela: `checkins` (Presenças Ativas)
Registra as pessoas presentes ou a caminho da quadra.

| Coluna | Tipo | Descrição |
| :--- | :--- | :--- |
| `id` | `SERIAL / UUID` (PK) | Identificador único do check-in |
| `court_id` | `FK -> courts.id` | Quadra associada |
| `nickname` | `VARCHAR(50)` | Apelido informado pelo usuário |
| `players_count` | `INTEGER` | Quantidade de jogadores no grupo (padrão: `1`, máx: `15`) |
| `session_token` | `VARCHAR(100)` | Token anônimo do navegador para evitar spam |
| `created_at` | `TIMESTAMP` | Horário em que o check-in foi realizado |
| `expires_at` | `TIMESTAMP` | Horário de expiração automática (`created_at + 2 horas`) |

### Tabela: `reports` (Ocorrências e Condições)
Armazena avisos recentes sobre a infraestrutura ou clima no local.

| Coluna | Tipo | Descrição |
| :--- | :--- | :--- |
| `id` | `SERIAL / UUID` (PK) | Identificador único do reporte |
| `court_id` | `FK -> courts.id` | Quadra associada |
| `issue_type` | `VARCHAR(50)` | Categoria (`sem_iluminacao`, `estrutura_danificada`, `piso_molhado`, `interditada`) |
| `description` | `VARCHAR(255)` | Detalhe opcional escrito pelo usuário |
| `created_at` | `TIMESTAMP` | Horário do reporte (válido por 6 horas na exibição) |

---

## 3. Regra de Negócio: Cálculo de Status

O status da quadra é calculado dinamicamente no backend somando o campo `players_count` de todos os `checkins` onde `expires_at > NOW()`:

* 🟢 **Livre (`FREE`):** `0` a `3` jogadores ativos.
* 🟡 **Movimentado (`MODERATE`):** `4` a `11` jogadores ativos.
* 🔴 **Ocupado / Lotado (`BUSY`):** `12` ou mais jogadores ativos.
* ⚠️ **Alerta Ativo:** Caso exista algum registro na tabela `reports` criado nas últimas 6 horas, a API retorna uma flag `has_recent_reports: true` junto com o último motivo reportado.

---

## 4. Endpoints da API (MVP)

### Quadras
* `GET /api/v1/courts`
  * **Query Params opcionais:** `?sport=basquete` | `?status=FREE`
  * **Retorno:** Lista de quadras com coordenadas, status calculado atual, total de jogadores ativos e alertas recentes.
* `GET /api/v1/courts/{court_id}`
  * **Retorno:** Detalhes da quadra, lista de apelidos/grupos com check-in ativo e histórico de reportes das últimas 6 horas.

### Interações
* `POST /api/v1/courts/{court_id}/checkin`
  * **Body:** `{ "nickname": "João", "players_count": 3, "session_token": "uuid-v4" }`
  * **Regra:** Impede que o mesmo `session_token` faça mais de 1 check-in ativo simultâneo na mesma quadra.
* `POST /api/v1/courts/{court_id}/reports`
  * **Body:** `{ "issue_type": "sem_iluminacao", "description": "Refletor norte apagado" }`
  * **Regra:** Rate limit por IP/sessão para evitar spam de alertas falsos.
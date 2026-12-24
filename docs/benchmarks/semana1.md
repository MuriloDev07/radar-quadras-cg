# Benchmark — Semana 1: Performance de Banco de Dados e Concorrência

**Projeto:** `radar-quadras-cg`  
**Ambiente:** PostgreSQL 16 (Docker), ~50.000 registros na tabela `courts`  
**Branch:** `perf/db-indexing-and-locking`

---

## 1. Otimização de Leitura (`EXPLAIN (ANALYZE, BUFFERS)`)

### Objetivo
Otimizar a consulta de listagem de quadras filtrada por `neighborhood` e `sport_type`, ordenada por `created_at DESC`, evitando leituras desnecessárias de páginas em disco/memória (*buffers*) e descartes de linhas.

### Estratégia Aplicada: Índice Composto ESR
Seguindo a regra **ESR (Equality → Sort/Range)**:
1. **Equality:** `neighborhood`, `sport_type` (filtram imediatamente o subconjunto exato de linhas na árvore B-Tree).
2. **Sort/Range:** `created_at DESC` (entrega o resultado já ordenado).

**Índice criado (`app/models/court.py`):**
```python
Index(
    "ix_courts_neighborhood_sport_created",
    "neighborhood",
    "sport_type",
    text("created_at DESC"),
)
```

### Comparativo: Antes vs. Depois

| Métrica | Antes (Sem Índice Composto) | Depois (`ix_courts_neighborhood_sport_created`) | Ganho / Redução |
| :--- | :--- | :--- | :--- |
| **Execution Time** | `~2.192 ms` | `~0.892 ms` | **~59,3% mais rápido** |
| **Shared Buffers Read/Hit** | `639 buffers` | `181 buffers` | **~71,7% menos leituras** |

### Principais Aprendizados
* A ordem das colunas em um índice composto é determinante: colocar `created_at` antes das colunas de igualdade forçaria o banco a varrer muito mais registros.
* Reduzir *buffers* é tão importante quanto reduzir o tempo em milissegundos, pois alivia o I/O e a pressão de memória sob alta concorrência em produção.

---

## 2. Concorrência e Locks (`SELECT ... FOR UPDATE`)

### Experimento Realizado
Duas sessões simultâneas no `psql` (Terminal A e Terminal B):
1. **Terminal A:** Abriu uma transação explícita (`BEGIN;`) e travou a linha `id = 1` com `SELECT id, name FROM courts WHERE id = 1 FOR UPDATE;` (prompt `=*#`).
2. **Terminal B:** Tentou executar `UPDATE courts SET name = 'Quadra dos Guris' WHERE id = 1;` — a sessão **congelou** aguardando a liberação do lock.
3. **Terminal A:** Executou `COMMIT;` — o Terminal B destravou imediatamente e retornou `UPDATE 1`.

### Regra de Ouro de Produção
* **Nunca** execute chamadas lentas (APIs externas, envio de e-mails, processamento pesado) enquanto segura uma transação aberta com lock.
* Locks longos causam *lock contention* e podem esgotar o **connection pool** do PostgreSQL, derrubando a API inteira (inclusive rotas de leitura simples).
* **Padrão recomendado:** travar → validar e gravar status intermediário → `COMMIT` em milissegundos → executar efeitos colaterais fora da transação.

---

## 3. Formalização no Código (Alembic)
* Configurado o Alembic (`backend/alembic.ini` e `backend/alembic/env.py`) apontando para `settings.DATABASE_URL` e `Base.metadata`.
* Corrigida a resolução do `.env` da raiz com `pathlib.Path` em `backend/app/core/config.py`.
* Gerada a migration inicial contendo as tabelas `courts`, `checkins`, `reports`, a constraint `uq_court_name_neighborhood` e o índice composto `ix_courts_neighborhood_sport_created`.
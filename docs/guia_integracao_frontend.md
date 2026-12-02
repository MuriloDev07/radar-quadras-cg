# 🏀⚽ Guia de Integração Front-end & Cadastro de Quadras — Radar de Quadras CG

Fala! O **Back-end (API REST)** do projeto está 100% concluído, testado e pronto para ser conectado ao Front-end e receber a lista completa de quadras da cidade.

Abaixo está tudo o que você precisa para rodar a API localmente, cadastrar as quadras levantadas e consumir os endpoints no mapa (`frontend/`).

---

## 1. Como subir o Back-end e o Banco de Dados

Certifique-se de ter o **Docker** e o **Docker Compose** instalados. Na raiz do projeto, execute:

```bash
# 1. Atualize sua branch main
git checkout main
git pull origin main

# 2. Crie o arquivo .env (caso ainda não tenha)
cp .env.example .env

# 3. Suba a API e o banco PostgreSQL
docker compose up -d --build
```

* **URL Base da API:** `http://localhost:8000`
* **Documentação Interativa (Swagger UI):** `http://localhost:8000/docs` *(você pode testar todas as rotas direto pelo navegador aqui)*

> **CORS já configurado:** A API já libera requisições vindas de `http://localhost:5500`, `http://127.0.0.1:5500` (VS Code Live Server) e portas `3000`.

---

## 2. Como adicionar as quadras levantadas (Seed)

Deixei uma base inicial com 12 quadras de Campina Grande para você já conseguir visualizar os pinos no mapa. Para adicionar o restante das quadras que você levantou:

1. Abra o arquivo: `backend/app/data/quadras_cg.json`
2. Adicione novos objetos seguindo exatamente este formato:

```json
{
  "name": "Nome Oficial ou Conhecido da Quadra",
  "neighborhood": "Bairro",
  "sport_type": "futsal",
  "latitude": -7.2216,
  "longitude": -35.8886,
  "is_covered": false
}
```

* **Regras dos campos:**
  * `name`: texto entre 3 e 120 caracteres.
  * `neighborhood`: texto entre 2 e 80 caracteres.
  * `sport_type`: modalidade principal em minúsculo (ex: `"futsal"`, `"basquete"`, `"volei"`, `"poliesportiva"`).
  * `latitude` e `longitude`: coordenadas decimais reais (você pode copiar direto clicando com o botão direito no Google Maps).
  * `is_covered`: `true` (coberta) ou `false` (descoberta).

3. **Rode o script de seed no terminal** para jogar as quadras novas para o banco:

```bash
docker compose exec api python -m app.seed
```

> **Dica:** Esse script é **idempotente** — ele verifica automaticamente se a quadra já existe no banco e insere apenas as novas, então você pode rodar esse comando quantas vezes quiser sem duplicar dados.

---

## 3. Contratos da API para o Front-end (`fetch`)

### A. Carregar todos os pinos do Mapa (Rota Principal)
Use esta rota ao carregar o mapa ou aplicar filtros. Ela já traz as coordenadas, a lotação atual e a quantidade de problemas reportados em uma única chamada:

* **Endpoint:** `GET http://localhost:8000/courts/map`
* **Query Params opcionais:** `?neighborhood=Catolé` e/ou `?sport_type=basquete`
* **Exemplo de Resposta (`200 OK`):**
```json
[
  {
    "id": 1,
    "name": "Quadra Poliesportiva da UEPB (Ginásio / Centro de Vivência)",
    "neighborhood": "Bodocongó",
    "sport_type": "basquete",
    "latitude": -7.2108,
    "longitude": -35.9145,
    "is_covered": true,
    "created_at": "2026-12-02T14:00:00Z",
    "status": "Livre",
    "active_players": 0,
    "open_reports_count": 0
  }
]
```
* **Cores sugeridas para os pinos conforme `status`:**
  * `"Livre"` (`0` jogadores) $\rightarrow$ Verde
  * `"Movimentado"` (`1` a `9` jogadores) $\rightarrow$ Amarelo / Laranja
  * `"Lotado"` (`10` ou mais jogadores) $\rightarrow$ Vermelho
  * Se `open_reports_count > 0` $\rightarrow$ Exibir ícone/badge de alerta de manutenção no card da quadra.

---

### B. Fazer Check-in na Quadra ("Estou jogando aqui")
Registra presença na quadra por **2 horas** (expira automaticamente depois disso).

* **Endpoint:** `POST http://localhost:8000/courts/{court_id}/checkin`
* **Body (`Content-Type: application/json`):**
```json
{
  "nickname": "Gabriel",
  "players_count": 4
}
```
* **Validações:**
  * `nickname`: 2 a 50 caracteres.
  * `players_count`: número inteiro entre `1` e `30`.
* **Respostas:**
  * `201 Created`: Check-in registrado (depois disso, recarregue o mapa ou o status da quadra para atualizar a cor do pino).
  * `409 Conflict`: Já existe um check-in ativo com esse mesmo apelido nessa quadra nas últimas 2 horas (exiba a mensagem `detail` do JSON para o usuário).

---

### C. Reportar Problema de Infraestrutura
Permite avisar outros jogadores sobre problemas na quadra.

* **Endpoint:** `POST http://localhost:8000/courts/{court_id}/reports`
* **Body (`Content-Type: application/json`):**
```json
{
  "category": "iluminacao",
  "description": "Dois refletores do lado norte estão queimados."
}
```
* **Categorias aceitas (`category` — obrigatório usar exatamente um destes valores):**
  * `"iluminacao"`
  * `"estrutura"`
  * `"piso"`
  * `"acesso"`
  * `"outros"`
* **Respostas:**
  * `201 Created`: Alerta criado.
  * `409 Conflict`: Já existe um alerta idêntico em aberto para essa quadra.

---

### D. Listar Alertas de uma Quadra (ao abrir o card/modal da quadra)
* **Endpoint:** `GET http://localhost:8000/courts/{court_id}/reports`
* **Exemplo de Resposta (`200 OK`):**
```json
[
  {
    "id": 1,
    "court_id": 1,
    "category": "iluminacao",
    "description": "Dois refletores do lado norte estão queimados.",
    "is_resolved": false,
    "created_at": "2026-12-02T15:10:00Z"
  }
]
```

### E. Marcar um Alerta como Resolvido (Opcional no MVP)
* **Endpoint:** `PATCH http://localhost:8000/courts/reports/{report_id}/resolve`
* **Resposta:** `200 OK` com `is_resolved: true`.

---

## 4. Fluxo de Git Combinado

1. Crie sua branch a partir da `main`:
   ```bash
   git checkout -b feat/frontend-map
   ```
2. Desenvolva os arquivos dentro de `frontend/` (e atualize `backend/app/data/quadras_cg.json` com as quadras novas).
3. Quando finalizar, faça commit, suba sua branch (`git push origin feat/frontend-map`) e abra um **Pull Request** para a `main` para revisarmos e integrarmos!
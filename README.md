# 🏀⚽ Radar de Quadras e Peladas — Campina Grande

Aplicação web *mobile-first* para consultar em tempo real a disponibilidade, lotação e condições de quadras públicas e espaços esportivos em Campina Grande - PB.

## 🎯 O Problema
Quem joga basquete, futsal ou vôlei de forma recreativa frequentemente perde tempo se deslocando até uma quadra pública sem saber se ela está livre, lotada, com a iluminação queimada ou interditada.

## ✨ Funcionalidades (MVP)
- **Mapa e Lista Interativa:** Visualização das quadras da cidade (entorno da UEPB, Açude Velho, Parque da Criança, bairros, etc.) com filtros por modalidade e status.
- **Status em Tempo Real:** Classificação automática da quadra (`Livre`, `Movimentado`, `Ocupado`) baseada nos check-ins ativos nas últimas 2 horas.
- **Check-in Rápido (Sem burocracia):** Registro de presença informando apenas um apelido e a quantidade de jogadores, sem necessidade de criar conta.
- **Reporte de Condições:** Alerta colaborativo sobre problemas na quadra (falta de iluminação, tabela/trave danificada, piso molhado ou chuva).

---

## 🛠️ Stack Tecnológica

* **Backend:** Python 3.11+ com **FastAPI**
* **Banco de Dados:** **PostgreSQL** (com SQLAlchemy)
* **Infraestrutura:** **Docker** e **Docker Compose**
* **Frontend:** HTML5, CSS3, JavaScript (Vanilla) e **Leaflet.js** (mapas interativos)

---

## 📁 Estrutura do Repositório

```text
radar-quadras-cg/
├── backend/                 # API REST em FastAPI e regras de negócio
│   ├── app/
│   │   ├── api/             # Rotas (courts, checkins, reports)
│   │   ├── core/            # Configurações, conexão com banco e segurança
│   │   ├── models/          # Modelos do banco de dados (SQLAlchemy)
│   │   ├── schemas/         # Validação de dados (Pydantic)
│   │   └── services/        # Cálculo de lotação e regras de status
│   ├── tests/               # Testes automatizados (Pytest)
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                # Interface Web Mobile-First + Mapa Leaflet
│   ├── assets/
│   ├── css/
│   ├── js/
│   └── index.html
├── docs/                    # Documentação técnica e base inicial de dados
│   ├── arquitetura.md       # Detalhamento técnico da arquitetura
│   └── quadras_cg.json      # Levantamento inicial das quadras de CG
├── docker-compose.yml       # Orquestração da API e do Banco de Dados
├── .gitignore
└── README.md
```

---

## 🚀 Como rodar o projeto localmente

### Pré-requisitos
* [Git](https://git-scm.com/)
* [Docker](https://www.docker.com/) e Docker Compose (para rodar o Backend e o Banco)
* Navegador web moderno (para rodar o Frontend)

### 1. Clonando o repositório
```bash
git clone https://github.com/SEU-USUARIO/radar-quadras-cg.git
cd radar-quadras-cg
```

### 2. Subindo o Backend e o Banco de Dados
Na raiz do projeto, execute:
```bash
docker-compose up --build
```
A API estará disponível em `http://localhost:8000` e a documentação interativa (Swagger) em `http://localhost:8000/docs`.

### 3. Rodando o Frontend
Como o frontend utiliza tecnologias web padrão, basta abrir o arquivo `frontend/index.html` diretamente no seu navegador ou utilizar a extensão **Live Server** no VS Code.

---

## 🤝 Fluxo de Contribuição (Git)

Para manter o código organizado, seguimos o fluxo abaixo:
1. Nunca faça commits diretamente na branch `main`.
2. Crie uma branch a partir da `main` para cada tarefa:
   - `feat/nome-da-funcionalidade` (novas funcionalidades)
   - `fix/nome-do-ajuste` (correções de bugs)
   - `docs/nome-da-documentacao` (alterações em documentos/dados)
3. Abra um **Pull Request (PR)** para revisão antes de realizar o merge na `main`.
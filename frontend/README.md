# 🗺️ Front-end — Radar de Quadras CG (Mobile-First)

Interface web responsiva (*mobile-first*) para visualização em mapa interativo das quadras públicas e comunitárias de Campina Grande - PB, permitindo consultar lotação em tempo real, registrar check-ins rápidos e reportar problemas de infraestrutura.

---

## 🛠️ Stack Prevista

* **Estrutura & Estilo:** HTML5 semântico e CSS3 responsivo (*mobile-first*)
* **Interatividade & Consumo REST:** JavaScript (Vanilla ES6+ com `fetch` API)
* **Mapas Interativos:** **Leaflet.js** + tiles OpenStreetMap

---

## 📁 Estrutura Sugerida

```text
frontend/
├── assets/             # Ícones customizados de pinos e modalidades
├── css/
│   └── styles.css      # Estilos responsivos (mapa fullscreen + bottom sheet / modais)
├── js/
│   ├── api.js          # Funções de comunicação com a API FastAPI (http://localhost:8000)
│   ├── map.js          # Inicialização do mapa Leaflet, marcadores e filtros
│   └── app.js          # Controle de modais de check-in, alertas e atualização de estado
├── index.html          # Ponto de entrada da aplicação
└── README.md
```

---

## 🚀 Como Executar Localmente

1. Certifique-se de que o Back-end esteja rodando via Docker (`http://localhost:8000`) e populado com o seed (`docker compose exec api python -m app.seed`).
2. Abra a pasta `frontend/` no VS Code e inicie o servidor local com a extensão **Live Server** (`http://127.0.0.1:5500` ou `http://localhost:5500`).
3. O CORS da API já está configurado para aceitar requisições dessas origens locais.

---

## 🔌 Integração com a API

Consulte o documento completo com exemplos de payloads, status HTTP e regras de exibição dos pinos em:
* [`../docs/guia_integracao_frontend.md`](../docs/guia_integracao_frontend.md)
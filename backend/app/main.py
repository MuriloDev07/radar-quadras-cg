from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Radar de Quadras e Peladas API",
    description="API para monitoramento em tempo real de quadras esportivas em Campina Grande.",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health", tags=["Sistema"])
def health_check():
    return {
        "status": "ok",
        "service": "radar-quadras-api",
        "environment": "development",
    }
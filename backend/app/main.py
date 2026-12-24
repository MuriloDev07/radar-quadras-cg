from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.courts import router as courts_router
from app.core.config import settings
from app.core.database import Base, engine
from app.models.checkin import CheckIn  # noqa: F401
from app.models.court import Court  # noqa: F401
from app.models.report import Report  # noqa: F401

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    description="API para monitoramento em tempo real de quadras esportivas em Campina Grande.", # noqa: E501
    version=settings.VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(courts_router)


@app.get("/health", tags=["Sistema"])
def health_check():
    return {
        "status": "ok",
        "service": settings.APP_NAME,
        "environment": settings.ENVIRONMENT,
    }

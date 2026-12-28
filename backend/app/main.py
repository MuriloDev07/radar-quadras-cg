from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.courts import router as courts_router
from app.core.config import settings
from app.core.database import Base, engine
from app.models.checkin import CheckIn  # noqa: F401
from app.models.court import Court  # noqa: F401
from app.models.report import Report  # noqa: F401
from app.core.redis import create_redis_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    redis_client = create_redis_client(settings.REDIS_URL)
    await redis_client.ping()
    app.state.redis = redis_client
    yield
    await redis_client.aclose()

app = FastAPI(
    title=settings.APP_NAME,
    description="API para monitoramento em tempo real de quadras esportivas em Campina Grande.", # noqa: E501
    version=settings.VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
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

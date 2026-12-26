
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.complaints import router as complaints_router
from app.core.config import settings
from app.core.database import Base, engine

# Import models so SQLAlchemy registers their tables.
from app.models import Complaint


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "AI-powered industrial maintenance complaint "
        "classification and management system."
    ),
    lifespan=lifespan,
)


app.include_router(complaints_router)


@app.get("/", tags=["General"])
def root():
    return {
        "message": "OpsFlo Intelligent Maintenance Agent is running",
        "version": settings.APP_VERSION,
    }


@app.get("/health", tags=["General"])
def health_check():
    return {
        "status": "healthy",
        "service": "maintenance-agent",
        "model": settings.OLLAMA_MODEL,
    }


import logging

from fastapi import FastAPI

from app.api.routes import router
from app.core.config import settings
from app.retrieval.vector_store import vector_store


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "An AI-powered industrial maintenance assistant "
        "that answers questions using retrieved maintenance manuals."
    ),
)

app.include_router(router)


@app.get("/", tags=["Health"])
def root():
    return {
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "message": "Maintenance RAG Assistant is running.",
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "vector_database": "ChromaDB",
        "indexed_chunks": vector_store.count(),
        "chat_model": settings.GEMINI_CHAT_MODEL,
        "embedding_model": settings.GEMINI_EMBEDDING_MODEL,
    }

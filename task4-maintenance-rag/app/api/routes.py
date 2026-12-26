
import logging

from fastapi import APIRouter, HTTPException

from app.embeddings.embedding_service import EmbeddingServiceError
from app.retrieval.vector_store import VectorStoreError
from app.schemas.rag_schemas import (
    QuestionRequest,
    QuestionResponse,
)
from app.services.generation_service import (
    GenerationServiceError,
    generation_service,
)


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["RAG Assistant"])


@router.post(
    "/ask",
    response_model=QuestionResponse,
    summary="Ask the maintenance knowledge assistant",
)
def ask_maintenance_question(request: QuestionRequest):
    """
    Retrieve relevant maintenance knowledge and generate
    an answer grounded in the indexed manuals.
    """

    try:
        result = generation_service.generate_answer(
            request.question
        )

        logger.info(
            "RAG question processed | grounded=%s | sources=%s",
            result["is_grounded"],
            len(result["sources"]),
        )

        for chunk in result["retrieved_chunks"]:
            logger.info(
                "Retrieved chunk | id=%s | source=%s | section=%s | similarity=%.4f",
                chunk["chunk_id"],
                chunk["source"],
                chunk["section"],
                chunk["similarity"],
            )

        return result

    except GenerationServiceError:
        logger.exception("Grounded answer generation failed.")

        raise HTTPException(
            status_code=503,
            detail="The maintenance assistant could not generate an answer.",
        )

    except RuntimeError:
        logger.exception("RAG knowledge base is unavailable.")

        raise HTTPException(
            status_code=503,
            detail="The maintenance knowledge base is unavailable.",
        )

    except (EmbeddingServiceError, VectorStoreError):
        logger.exception("Embedding or vector database service is unavailable.")

        raise HTTPException(
            status_code=503,
            detail="The maintenance assistant is temporarily unavailable.",
        )

    except Exception:
        logger.exception("Unexpected error while processing RAG question.")

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred.",
        )

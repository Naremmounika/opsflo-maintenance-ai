
import ollama

from app.core.config import settings


class EmbeddingServiceError(Exception):
    """Raised when text embedding generation fails."""


class EmbeddingService:

    def __init__(self):
        self.client = ollama.Client(host=settings.OLLAMA_HOST)
        self.model = settings.OLLAMA_EMBEDDING_MODEL

    def embed_text(self, text: str) -> list[float]:
        """Generate a query embedding."""
        if not text or not text.strip():
            raise ValueError("Cannot embed empty text.")

        try:
            response = self.client.embed(
                model=self.model,
                input=f"search_query: {text.strip()}",
            )

            embeddings = response.get("embeddings", [])

            if not embeddings or not embeddings[0]:
                raise EmbeddingServiceError(
                    "The embedding model returned an empty vector."
                )

            return embeddings[0]

        except EmbeddingServiceError:
            raise
        except Exception as exc:
            raise EmbeddingServiceError(
                f"Unable to generate query embedding: {exc}"
            ) from exc

    def embed_texts(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        """Generate document embeddings in a batch."""
        if not texts:
            return []

        if any(not text or not text.strip() for text in texts):
            raise ValueError(
                "The input list must not contain empty text."
            )

        try:
            response = self.client.embed(
                model=self.model,
                input=[
                    f"search_document: {text.strip()}"
                    for text in texts
                ],
            )

            embeddings = response.get("embeddings", [])

            if len(embeddings) != len(texts):
                raise EmbeddingServiceError(
                    "Embedding count does not match input count."
                )

            if any(not embedding for embedding in embeddings):
                raise EmbeddingServiceError(
                    "The embedding model returned an empty vector."
                )

            return embeddings

        except EmbeddingServiceError:
            raise
        except Exception as exc:
            raise EmbeddingServiceError(
                f"Unable to generate document embeddings: {exc}"
            ) from exc


embedding_service = EmbeddingService()

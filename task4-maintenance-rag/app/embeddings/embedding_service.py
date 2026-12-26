
from google import genai
from google.genai import types

from app.core.config import settings


class EmbeddingServiceError(Exception):
    """Raised when text embedding generation fails."""


class EmbeddingService:

    def __init__(self):
        self.client = None
        self.model = settings.GEMINI_EMBEDDING_MODEL

    def _get_client(self):
        if not settings.GEMINI_API_KEY:
            raise EmbeddingServiceError(
                "Gemini API key is not configured."
            )

        if self.client is None:
            self.client = genai.Client(
                api_key=settings.GEMINI_API_KEY
            )

        return self.client

    def embed_text(self, text: str) -> list[float]:
        """Generate a query embedding."""

        if not text or not text.strip():
            raise ValueError("Cannot embed empty text.")

        try:
            response = self._get_client().models.embed_content(
                model=self.model,
                contents=text.strip(),
                config=types.EmbedContentConfig(
                    task_type="RETRIEVAL_QUERY",
                    output_dimensionality=768,
                ),
            )

            if not response.embeddings:
                raise EmbeddingServiceError(
                    "The embedding model returned an empty vector."
                )

            values = response.embeddings[0].values

            if not values:
                raise EmbeddingServiceError(
                    "The embedding model returned an empty vector."
                )

            return values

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
            response = self._get_client().models.embed_content(
                model=self.model,
                contents=[text.strip() for text in texts],
                config=types.EmbedContentConfig(
                    task_type="RETRIEVAL_DOCUMENT",
                    output_dimensionality=768,
                ),
            )

            embeddings = [
                embedding.values
                for embedding in (response.embeddings or [])
            ]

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


import chromadb

from app.core.config import CHROMA_DIR, settings
from app.ingestion.document_loader import DocumentChunk


class VectorStoreError(Exception):
    """Raised when vector database operations fail."""


class VectorStore:

    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=str(CHROMA_DIR)
        )

        self.collection = self.client.get_or_create_collection(
            name=settings.CHROMA_COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

    def index_documents(
        self,
        documents: list[DocumentChunk],
        embeddings: list[list[float]],
    ) -> int:
        """
        Store document chunks and their embeddings.

        Existing records are replaced during a full reindex,
        preventing stale chunks from remaining in the collection.
        """
        if not documents:
            raise ValueError("No documents provided for indexing.")

        if len(documents) != len(embeddings):
            raise ValueError(
                "Document count and embedding count must match."
            )

        if any(not embedding for embedding in embeddings):
            raise ValueError("Embeddings must not be empty.")

        try:
            # Remove previous records to keep the index synchronized
            # with the current source manuals.
            existing = self.collection.get()

            if existing["ids"]:
                self.collection.delete(ids=existing["ids"])

            self.collection.upsert(
                ids=[document.chunk_id for document in documents],
                embeddings=embeddings,
                documents=[document.content for document in documents],
                metadatas=[
                    {
                        "source": document.source,
                        "section": document.section,
                        "chunk_index": document.chunk_index,
                    }
                    for document in documents
                ],
            )

            return self.collection.count()

        except Exception as exc:
            raise VectorStoreError(
                f"Unable to index documents in ChromaDB: {exc}"
            ) from exc

    def search(
        self,
        query_embedding: list[float],
        top_k: int = 5,
    ) -> list[dict]:
        """Retrieve the most similar document chunks."""
        if not query_embedding:
            raise ValueError("Query embedding must not be empty.")

        if top_k < 1:
            raise ValueError("top_k must be at least 1.")

        try:
            if self.collection.count() == 0:
                return []

            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=min(top_k, self.collection.count()),
                include=[
                    "documents",
                    "metadatas",
                    "distances",
                ],
            )

            retrieved_documents = []

            ids = results.get("ids", [[]])[0]
            contents = results.get("documents", [[]])[0]
            metadatas = results.get("metadatas", [[]])[0]
            distances = results.get("distances", [[]])[0]

            for chunk_id, content, metadata, distance in zip(
                ids,
                contents,
                metadatas,
                distances,
            ):
                retrieved_documents.append(
                    {
                        "chunk_id": chunk_id,
                        "content": content,
                        "source": metadata["source"],
                        "section": metadata["section"],
                        "chunk_index": metadata["chunk_index"],
                        "distance": float(distance),
                        "similarity": float(1 - distance),
                    }
                )

            return retrieved_documents

        except Exception as exc:
            raise VectorStoreError(
                f"Unable to retrieve documents from ChromaDB: {exc}"
            ) from exc

    def count(self) -> int:
        """Return the number of indexed chunks."""
        return self.collection.count()


vector_store = VectorStore()

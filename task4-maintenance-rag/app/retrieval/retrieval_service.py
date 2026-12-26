
from app.embeddings.embedding_service import embedding_service
from app.retrieval.vector_store import vector_store


class RetrievalService:

    def __init__(
        self,
        top_k: int = 5,
        similarity_threshold: float = 0.60,
    ):
        self.top_k = top_k
        self.similarity_threshold = similarity_threshold

    def retrieve(self, question: str) -> dict:
        """Retrieve relevant maintenance knowledge for a question."""

        if not question or not question.strip():
            raise ValueError("Question must not be empty.")

        if vector_store.count() == 0:
            raise RuntimeError(
                "Knowledge base is empty. Index maintenance manuals first."
            )

        query_embedding = embedding_service.embed_text(
            question.strip()
        )

        results = vector_store.search(
            query_embedding=query_embedding,
            top_k=self.top_k,
        )

        relevant_results = [
            result
            for result in results
            if result["similarity"] >= self.similarity_threshold
        ]

        return {
            "question": question,
            "retrieved_count": len(results),
            "relevant_count": len(relevant_results),
            "similarity_threshold": self.similarity_threshold,
            "results": relevant_results,
        }


retrieval_service = RetrievalService()

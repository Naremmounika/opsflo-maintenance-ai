
from app.embeddings.embedding_service import embedding_service
from app.ingestion.document_loader import load_maintenance_documents
from app.retrieval.vector_store import vector_store


def index_maintenance_knowledge() -> dict:
    """Load, embed, and index all maintenance manuals."""

    documents = load_maintenance_documents()

    if not documents:
        raise ValueError("No maintenance document chunks found.")

    embeddings = embedding_service.embed_texts(
        [document.content for document in documents]
    )

    indexed_count = vector_store.index_documents(
        documents=documents,
        embeddings=embeddings,
    )

    return {
        "status": "success",
        "source_manuals": len(set(d.source for d in documents)),
        "total_chunks": len(documents),
        "indexed_chunks": indexed_count,
        "embedding_dimensions": len(embeddings[0]),
        "embedding_model": embedding_service.model,
        "vector_database": "ChromaDB",
    }

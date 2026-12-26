
import pytest

from app.ingestion.document_loader import DocumentChunk
from app.retrieval.vector_store import (
    VectorStore,
    VectorStoreError,
)


class FakeCollection:

    def __init__(self):
        self.records = {}
        self.deleted_ids = []
        self.upserted_data = None
        self.should_fail = False

    def count(self):
        return len(self.records)

    def get(self):
        return {"ids": list(self.records.keys())}

    def delete(self, ids):
        self.deleted_ids.extend(ids)

        for record_id in ids:
            self.records.pop(record_id, None)

    def upsert(
        self,
        ids,
        embeddings,
        documents,
        metadatas,
    ):
        if self.should_fail:
            raise RuntimeError("Database write failed")

        self.upserted_data = {
            "ids": ids,
            "embeddings": embeddings,
            "documents": documents,
            "metadatas": metadatas,
        }

        for index, record_id in enumerate(ids):
            self.records[record_id] = {
                "embedding": embeddings[index],
                "document": documents[index],
                "metadata": metadatas[index],
            }

    def query(
        self,
        query_embeddings,
        n_results,
        include,
    ):
        if self.should_fail:
            raise RuntimeError("Database query failed")

        records = list(self.records.items())[:n_results]

        return {
            "ids": [[record_id for record_id, _ in records]],
            "documents": [
                [record["document"] for _, record in records]
            ],
            "metadatas": [
                [record["metadata"] for _, record in records]
            ],
            "distances": [
                [0.2 for _ in records]
            ],
        }


@pytest.fixture
def store():
    instance = object.__new__(VectorStore)
    instance.collection = FakeCollection()
    return instance


@pytest.fixture
def sample_documents():
    return [
        DocumentChunk(
            chunk_id="motor-1",
            source="motor-manual.md",
            section="Motor Overheating",
            chunk_index=0,
            content="Inspect motor cooling and ventilation.",
        ),
        DocumentChunk(
            chunk_id="pump-1",
            source="pump-manual.md",
            section="Pump Maintenance",
            chunk_index=1,
            content="Inspect pump vibration and leakage.",
        ),
    ]


@pytest.fixture
def sample_embeddings():
    return [
        [0.1, 0.2, 0.3],
        [0.4, 0.5, 0.6],
    ]


def test_index_documents_stores_chunks_and_metadata(
    store,
    sample_documents,
    sample_embeddings,
):
    result = store.index_documents(
        sample_documents,
        sample_embeddings,
    )

    assert result == 2
    assert store.collection.count() == 2

    first_record = store.collection.records["motor-1"]

    assert first_record["document"] == (
        "Inspect motor cooling and ventilation."
    )
    assert first_record["metadata"]["source"] == "motor-manual.md"
    assert first_record["metadata"]["section"] == "Motor Overheating"


def test_index_documents_replaces_existing_records(
    store,
    sample_documents,
    sample_embeddings,
):
    store.collection.records["old-record"] = {
        "embedding": [0.1, 0.2, 0.3],
        "document": "Old maintenance content",
        "metadata": {},
    }

    store.index_documents(
        sample_documents,
        sample_embeddings,
    )

    assert "old-record" in store.collection.deleted_ids
    assert "old-record" not in store.collection.records
    assert store.collection.count() == 2


def test_index_documents_rejects_empty_documents(store):
    with pytest.raises(ValueError, match="No documents"):
        store.index_documents([], [])


def test_index_documents_rejects_mismatched_counts(
    store,
    sample_documents,
):
    with pytest.raises(ValueError, match="must match"):
        store.index_documents(
            sample_documents,
            [[0.1, 0.2, 0.3]],
        )


def test_index_documents_rejects_empty_embeddings(
    store,
    sample_documents,
):
    with pytest.raises(ValueError, match="must not be empty"):
        store.index_documents(
            sample_documents,
            [[], [0.4, 0.5, 0.6]],
        )


def test_index_documents_wraps_database_errors(
    store,
    sample_documents,
    sample_embeddings,
):
    store.collection.should_fail = True

    with pytest.raises(
        VectorStoreError,
        match="Unable to index documents",
    ):
        store.index_documents(
            sample_documents,
            sample_embeddings,
        )


def test_search_returns_chunks_with_similarity_scores(
    store,
    sample_documents,
    sample_embeddings,
):
    store.index_documents(
        sample_documents,
        sample_embeddings,
    )

    results = store.search(
        query_embedding=[0.2, 0.3, 0.4],
        top_k=2,
    )

    assert len(results) == 2

    first_result = results[0]

    assert first_result["chunk_id"] == "motor-1"
    assert first_result["source"] == "motor-manual.md"
    assert first_result["section"] == "Motor Overheating"
    assert first_result["distance"] == pytest.approx(0.2)
    assert first_result["similarity"] == pytest.approx(0.8)


def test_search_returns_empty_list_for_empty_collection(store):
    results = store.search(
        query_embedding=[0.1, 0.2, 0.3],
    )

    assert results == []


def test_search_rejects_empty_query_embedding(store):
    with pytest.raises(ValueError, match="must not be empty"):
        store.search([])


@pytest.mark.parametrize("top_k", [0, -1])
def test_search_rejects_invalid_top_k(store, top_k):
    with pytest.raises(ValueError, match="at least 1"):
        store.search(
            query_embedding=[0.1, 0.2, 0.3],
            top_k=top_k,
        )


def test_search_wraps_database_errors(
    store,
    sample_documents,
    sample_embeddings,
):
    store.index_documents(
        sample_documents,
        sample_embeddings,
    )

    store.collection.should_fail = True

    with pytest.raises(
        VectorStoreError,
        match="Unable to retrieve documents",
    ):
        store.search(
            query_embedding=[0.1, 0.2, 0.3],
        )


def test_count_returns_number_of_indexed_chunks(
    store,
    sample_documents,
    sample_embeddings,
):
    store.index_documents(
        sample_documents,
        sample_embeddings,
    )

    assert store.count() == 2


import pytest

from app.retrieval.retrieval_service import RetrievalService


@pytest.fixture
def service(monkeypatch):
    instance = RetrievalService(
        top_k=5,
        similarity_threshold=0.60,
    )

    monkeypatch.setattr(
        "app.retrieval.retrieval_service.vector_store.count",
        lambda: 3,
    )

    monkeypatch.setattr(
        "app.retrieval.retrieval_service.embedding_service.embed_text",
        lambda question: [0.1, 0.2, 0.3],
    )

    return instance


def test_retrieve_returns_only_relevant_chunks(
    service,
    monkeypatch,
):
    sample_results = [
        {
            "chunk_id": "motor-1",
            "content": "Motor overheating information.",
            "source": "motor-manual.md",
            "section": "Motor Overheating",
            "chunk_index": 0,
            "distance": 0.15,
            "similarity": 0.85,
        },
        {
            "chunk_id": "pump-1",
            "content": "Pump maintenance information.",
            "source": "pump-manual.md",
            "section": "Pump Maintenance",
            "chunk_index": 1,
            "distance": 0.35,
            "similarity": 0.65,
        },
        {
            "chunk_id": "sensor-1",
            "content": "Sensor maintenance information.",
            "source": "sensor-manual.md",
            "section": "Sensor Maintenance",
            "chunk_index": 2,
            "distance": 0.55,
            "similarity": 0.45,
        },
    ]

    captured = {}

    def mock_search(query_embedding, top_k):
        captured["query_embedding"] = query_embedding
        captured["top_k"] = top_k
        return sample_results

    monkeypatch.setattr(
        "app.retrieval.retrieval_service.vector_store.search",
        mock_search,
    )

    result = service.retrieve("Why is the motor overheating?")

    assert result["question"] == "Why is the motor overheating?"
    assert result["retrieved_count"] == 3
    assert result["relevant_count"] == 2
    assert result["similarity_threshold"] == 0.60

    assert len(result["results"]) == 2
    assert result["results"][0]["chunk_id"] == "motor-1"
    assert result["results"][1]["chunk_id"] == "pump-1"

    assert captured["query_embedding"] == [0.1, 0.2, 0.3]
    assert captured["top_k"] == 5


def test_retrieve_returns_no_results_when_all_scores_are_below_threshold(
    service,
    monkeypatch,
):
    monkeypatch.setattr(
        "app.retrieval.retrieval_service.vector_store.search",
        lambda **kwargs: [
            {
                "chunk_id": "unrelated-1",
                "content": "Unrelated content.",
                "source": "manual.md",
                "section": "General",
                "chunk_index": 0,
                "distance": 0.55,
                "similarity": 0.45,
            }
        ],
    )

    result = service.retrieve("How do I bake a cake?")

    assert result["retrieved_count"] == 1
    assert result["relevant_count"] == 0
    assert result["results"] == []


def test_retrieve_accepts_score_equal_to_threshold(
    service,
    monkeypatch,
):
    monkeypatch.setattr(
        "app.retrieval.retrieval_service.vector_store.search",
        lambda **kwargs: [
            {
                "chunk_id": "motor-1",
                "content": "Motor information.",
                "source": "motor-manual.md",
                "section": "Motor Maintenance",
                "chunk_index": 0,
                "distance": 0.40,
                "similarity": 0.60,
            }
        ],
    )

    result = service.retrieve("How do I maintain a motor?")

    assert result["relevant_count"] == 1
    assert result["results"][0]["similarity"] == 0.60


def test_retrieve_rejects_empty_question(service):
    with pytest.raises(ValueError, match="must not be empty"):
        service.retrieve("   ")


def test_retrieve_rejects_empty_knowledge_base(
    service,
    monkeypatch,
):
    monkeypatch.setattr(
        "app.retrieval.retrieval_service.vector_store.count",
        lambda: 0,
    )

    with pytest.raises(
        RuntimeError,
        match="Knowledge base is empty",
    ):
        service.retrieve("Why is the motor overheating?")

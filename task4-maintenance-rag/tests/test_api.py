
import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.api.routes import generation_service
from app.services.generation_service import GenerationServiceError
from app.embeddings.embedding_service import EmbeddingServiceError
from app.retrieval.vector_store import VectorStoreError

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200

    data = response.json()

    assert data["application"] == "OpsFlo Maintenance RAG Assistant"
    assert data["version"] == "1.0.0"
    assert "running" in data["message"]


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert data["vector_database"] == "ChromaDB"
    assert data["indexed_chunks"] >= 0
    assert data["chat_model"] == "qwen2.5:3b-instruct"
    assert data["embedding_model"] == "nomic-embed-text:latest"


def test_ask_endpoint_returns_grounded_answer(monkeypatch):
    expected_result = {
        "question": "Why is the motor overheating?",
        "answer": "Inspect motor cooling and ventilation.",
        "is_grounded": True,
        "sources": [
            {
                "source": "electric-motor-maintenance.md",
                "section": "Motor Overheating",
            }
        ],
        "retrieved_chunks": [
            {
                "chunk_id": "motor-1",
                "content": "Inspect motor cooling and ventilation.",
                "source": "electric-motor-maintenance.md",
                "section": "Motor Overheating",
                "chunk_index": 0,
                "distance": 0.2,
                "similarity": 0.8,
            }
        ],
    }

    monkeypatch.setattr(
        generation_service,
        "generate_answer",
        lambda question: expected_result,
    )

    response = client.post(
        "/api/v1/ask",
        json={
            "question": "Why is the motor overheating?"
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["answer"] == expected_result["answer"]
    assert data["is_grounded"] is True
    assert len(data["sources"]) == 1
    assert len(data["retrieved_chunks"]) == 1


def test_ask_endpoint_returns_abstention(monkeypatch):
    expected_result = {
        "question": "How do I bake a cake?",
        "answer": (
            "I don't have enough information in the maintenance "
            "manuals to answer this question reliably."
        ),
        "is_grounded": False,
        "sources": [],
        "retrieved_chunks": [],
    }

    monkeypatch.setattr(
        generation_service,
        "generate_answer",
        lambda question: expected_result,
    )

    response = client.post(
        "/api/v1/ask",
        json={
            "question": "How do I bake a cake?"
        },
    )

    assert response.status_code == 200
    assert response.json()["is_grounded"] is False
    assert response.json()["sources"] == []


@pytest.mark.parametrize(
    "question",
    [
        "",
        "  ",
        "ab",
        "x" * 1001,
    ],
)
def test_ask_endpoint_rejects_invalid_questions(question):
    response = client.post(
        "/api/v1/ask",
        json={"question": question},
    )

    assert response.status_code == 422


def test_ask_endpoint_rejects_missing_question():
    response = client.post(
        "/api/v1/ask",
        json={},
    )

    assert response.status_code == 422


def test_ask_endpoint_returns_503_for_generation_error(
    monkeypatch,
):
    def mock_generate(question):
        raise GenerationServiceError("LLM unavailable")

    monkeypatch.setattr(
        generation_service,
        "generate_answer",
        mock_generate,
    )

    response = client.post(
        "/api/v1/ask",
        json={
            "question": "Why is the motor overheating?"
        },
    )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "The maintenance assistant could not generate an answer."
    )


def test_ask_endpoint_returns_503_for_unavailable_knowledge_base(
    monkeypatch,
):
    def mock_generate(question):
        raise RuntimeError("Knowledge base unavailable")

    monkeypatch.setattr(
        generation_service,
        "generate_answer",
        mock_generate,
    )

    response = client.post(
        "/api/v1/ask",
        json={
            "question": "Why is the motor overheating?"
        },
    )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "The maintenance knowledge base is unavailable."
    )


def test_ask_endpoint_returns_500_for_unexpected_error(
    monkeypatch,
):
    def mock_generate(question):
        raise Exception("Unexpected internal error")

    monkeypatch.setattr(
        generation_service,
        "generate_answer",
        mock_generate,
    )

    response = client.post(
        "/api/v1/ask",
        json={
            "question": "Why is the motor overheating?"
        },
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "An unexpected error occurred."
    )

def test_ask_endpoint_returns_503_for_embedding_error(monkeypatch):
    def mock_generate(question):
        raise EmbeddingServiceError("Ollama embedding service unavailable")

    monkeypatch.setattr(
        generation_service,
        "generate_answer",
        mock_generate,
    )

    response = client.post(
        "/api/v1/ask",
        json={"question": "Why is the motor overheating?"},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "The maintenance assistant is temporarily unavailable."
    )


def test_ask_endpoint_returns_503_for_vector_store_error(monkeypatch):
    def mock_generate(question):
        raise VectorStoreError("ChromaDB unavailable")

    monkeypatch.setattr(
        generation_service,
        "generate_answer",
        mock_generate,
    )

    response = client.post(
        "/api/v1/ask",
        json={"question": "Why is the motor overheating?"},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "The maintenance assistant is temporarily unavailable."
    )

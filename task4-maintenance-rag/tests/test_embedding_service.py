
from types import SimpleNamespace

import pytest

from app.embeddings.embedding_service import (
    EmbeddingService,
    EmbeddingServiceError,
)


@pytest.fixture
def service():
    return EmbeddingService()


def mock_gemini_client(callback):
    return SimpleNamespace(
        models=SimpleNamespace(
            embed_content=callback,
        )
    )


def test_embed_text_generates_query_embedding(service, monkeypatch):
    expected_embedding = [0.1, 0.2, 0.3]
    captured = {}

    def mock_embed_content(**kwargs):
        captured.update(kwargs)

        return SimpleNamespace(
            embeddings=[
                SimpleNamespace(values=expected_embedding)
            ]
        )

    monkeypatch.setattr(
        service,
        "_get_client",
        lambda: mock_gemini_client(mock_embed_content),
    )

    result = service.embed_text("motor overheating")

    assert result == expected_embedding
    assert captured["model"] == service.model
    assert captured["contents"] == "motor overheating"
    assert captured["config"].task_type == "RETRIEVAL_QUERY"


def test_embed_texts_generates_document_embeddings(
    service,
    monkeypatch,
):
    expected_embeddings = [
        [0.1, 0.2, 0.3],
        [0.4, 0.5, 0.6],
    ]

    captured = {}

    def mock_embed_content(**kwargs):
        captured.update(kwargs)

        return SimpleNamespace(
            embeddings=[
                SimpleNamespace(values=embedding)
                for embedding in expected_embeddings
            ]
        )

    monkeypatch.setattr(
        service,
        "_get_client",
        lambda: mock_gemini_client(mock_embed_content),
    )

    result = service.embed_texts(
        ["Motor maintenance", "Pump maintenance"]
    )

    assert result == expected_embeddings
    assert captured["model"] == service.model
    assert captured["contents"] == [
        "Motor maintenance",
        "Pump maintenance",
    ]
    assert captured["config"].task_type == "RETRIEVAL_DOCUMENT"


def test_embed_text_rejects_empty_input(service):
    with pytest.raises(ValueError):
        service.embed_text("   ")


def test_embed_texts_returns_empty_list_for_empty_batch(service):
    assert service.embed_texts([]) == []


def test_embed_texts_rejects_empty_text_in_batch(service):
    with pytest.raises(ValueError):
        service.embed_texts(["valid text", "   "])


def test_embed_text_raises_error_for_empty_embedding(
    service,
    monkeypatch,
):
    def mock_embed_content(**kwargs):
        return SimpleNamespace(
            embeddings=[
                SimpleNamespace(values=[])
            ]
        )

    monkeypatch.setattr(
        service,
        "_get_client",
        lambda: mock_gemini_client(mock_embed_content),
    )

    with pytest.raises(
        EmbeddingServiceError,
        match="empty vector",
    ):
        service.embed_text("motor overheating")


def test_embed_texts_validates_embedding_count(
    service,
    monkeypatch,
):
    def mock_embed_content(**kwargs):
        return SimpleNamespace(
            embeddings=[
                SimpleNamespace(values=[0.1, 0.2])
            ]
        )

    monkeypatch.setattr(
        service,
        "_get_client",
        lambda: mock_gemini_client(mock_embed_content),
    )

    with pytest.raises(
        EmbeddingServiceError,
        match="count does not match",
    ):
        service.embed_texts(["motor", "pump"])


def test_embed_texts_rejects_empty_embedding_vector(
    service,
    monkeypatch,
):
    def mock_embed_content(**kwargs):
        return SimpleNamespace(
            embeddings=[
                SimpleNamespace(values=[0.1, 0.2]),
                SimpleNamespace(values=[]),
            ]
        )

    monkeypatch.setattr(
        service,
        "_get_client",
        lambda: mock_gemini_client(mock_embed_content),
    )

    with pytest.raises(
        EmbeddingServiceError,
        match="empty vector",
    ):
        service.embed_texts(["motor", "pump"])


def test_embed_text_wraps_client_errors(
    service,
    monkeypatch,
):
    def mock_embed_content(**kwargs):
        raise ConnectionError("Gemini unavailable")

    monkeypatch.setattr(
        service,
        "_get_client",
        lambda: mock_gemini_client(mock_embed_content),
    )

    with pytest.raises(
        EmbeddingServiceError,
        match="Unable to generate query embedding",
    ):
        service.embed_text("motor overheating")


def test_embed_texts_wraps_client_errors(
    service,
    monkeypatch,
):
    def mock_embed_content(**kwargs):
        raise ConnectionError("Gemini unavailable")

    monkeypatch.setattr(
        service,
        "_get_client",
        lambda: mock_gemini_client(mock_embed_content),
    )

    with pytest.raises(
        EmbeddingServiceError,
        match="Unable to generate document embeddings",
    ):
        service.embed_texts(["motor", "pump"])

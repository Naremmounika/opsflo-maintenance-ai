
import pytest

from app.embeddings.embedding_service import (
    EmbeddingService,
    EmbeddingServiceError,
)


@pytest.fixture
def service():
    return EmbeddingService()


def test_embed_text_generates_query_embedding(service, monkeypatch):
    expected_embedding = [0.1, 0.2, 0.3]
    captured = {}

    def mock_embed(**kwargs):
        captured.update(kwargs)
        return {"embeddings": [expected_embedding]}

    monkeypatch.setattr(service.client, "embed", mock_embed)

    result = service.embed_text("motor overheating")

    assert result == expected_embedding
    assert captured["model"] == service.model
    assert captured["input"] == "search_query: motor overheating"


def test_embed_texts_generates_document_embeddings(
    service,
    monkeypatch,
):
    expected_embeddings = [
        [0.1, 0.2, 0.3],
        [0.4, 0.5, 0.6],
    ]

    captured = {}

    def mock_embed(**kwargs):
        captured.update(kwargs)
        return {"embeddings": expected_embeddings}

    monkeypatch.setattr(service.client, "embed", mock_embed)

    result = service.embed_texts(
        ["Motor maintenance", "Pump maintenance"]
    )

    assert result == expected_embeddings

    assert captured["input"] == [
        "search_document: Motor maintenance",
        "search_document: Pump maintenance",
    ]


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
    monkeypatch.setattr(
        service.client,
        "embed",
        lambda **kwargs: {"embeddings": [[]]},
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
    monkeypatch.setattr(
        service.client,
        "embed",
        lambda **kwargs: {"embeddings": [[0.1, 0.2]]},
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
    monkeypatch.setattr(
        service.client,
        "embed",
        lambda **kwargs: {
            "embeddings": [[0.1, 0.2], []]
        },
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
    def mock_embed(**kwargs):
        raise ConnectionError("Ollama unavailable")

    monkeypatch.setattr(service.client, "embed", mock_embed)

    with pytest.raises(
        EmbeddingServiceError,
        match="Unable to generate query embedding",
    ):
        service.embed_text("motor overheating")



def test_embed_texts_wraps_client_errors(
    service,
    monkeypatch,
):
    def mock_embed(**kwargs):
        raise ConnectionError("Ollama unavailable")

    monkeypatch.setattr(service.client, "embed", mock_embed)

    with pytest.raises(
        EmbeddingServiceError,
        match="Unable to generate document embeddings",
    ):
        service.embed_texts(["motor", "pump"])


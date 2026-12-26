
import json
from types import SimpleNamespace

import pytest

from app.services.generation_service import (
    ABSTENTION_MESSAGE,
    GenerationService,
    GenerationServiceError,
)


@pytest.fixture
def service(monkeypatch):
    instance = GenerationService()

    retrieved_chunks = [
        {
            "chunk_id": "motor-1",
            "content": "Inspect motor cooling and ventilation.",
            "source": "electric-motor-maintenance.md",
            "section": "Motor Overheating",
            "chunk_index": 0,
            "distance": 0.2,
            "similarity": 0.8,
        }
    ]

    monkeypatch.setattr(
        "app.services.generation_service.retrieval_service.retrieve",
        lambda question: {
            "question": question,
            "retrieved_count": 1,
            "relevant_count": 1,
            "similarity_threshold": 0.60,
            "results": retrieved_chunks,
        },
    )

    return instance


def mock_gemini_response(data):
    return SimpleNamespace(text=json.dumps(data))


def mock_gemini_client(callback):
    return SimpleNamespace(
        models=SimpleNamespace(
            generate_content=callback,
        )
    )


def test_generate_answer_returns_grounded_answer(
    service,
    monkeypatch,
):
    expected_answer = (
        "Inspect the motor cooling system and ventilation."
    )

    generated_data = {
        "answer": expected_answer,
        "insufficient_information": False,
        "citations": [
            {
                "source": "electric-motor-maintenance.md",
                "section": "Motor Overheating",
            }
        ],
    }

    captured = {}

    def mock_generate_content(**kwargs):
        captured.update(kwargs)
        return mock_gemini_response(generated_data)

    monkeypatch.setattr(
        service,
        "_get_client",
        lambda: mock_gemini_client(mock_generate_content),
    )

    result = service.generate_answer(
        "Why is the motor overheating?"
    )

    assert result["answer"] == expected_answer
    assert result["is_grounded"] is True

    assert result["sources"] == [
        {
            "source": "electric-motor-maintenance.md",
            "section": "Motor Overheating",
        }
    ]

    assert len(result["retrieved_chunks"]) == 1
    assert captured["model"] == service.model
    assert captured["config"].temperature == 0
    assert captured["config"].response_mime_type == "application/json"


def test_generate_answer_abstains_when_no_relevant_chunks(
    service,
    monkeypatch,
):
    monkeypatch.setattr(
        "app.services.generation_service.retrieval_service.retrieve",
        lambda question: {
            "question": question,
            "retrieved_count": 0,
            "relevant_count": 0,
            "similarity_threshold": 0.60,
            "results": [],
        },
    )

    def unexpected_generation():
        pytest.fail("Gemini should not be called without relevant evidence.")

    monkeypatch.setattr(
        service,
        "_get_client",
        unexpected_generation,
    )

    result = service.generate_answer(
        "How do I bake a chocolate cake?"
    )

    assert result["answer"] == ABSTENTION_MESSAGE
    assert result["is_grounded"] is False
    assert result["sources"] == []
    assert result["retrieved_chunks"] == []


def test_generate_answer_abstains_when_llm_reports_insufficient_information(
    service,
    monkeypatch,
):
    generated_data = {
        "answer": "Insufficient information.",
        "insufficient_information": True,
        "citations": [],
    }

    monkeypatch.setattr(
        service,
        "_get_client",
        lambda: mock_gemini_client(
            lambda **kwargs: mock_gemini_response(generated_data)
        ),
    )

    result = service.generate_answer(
        "What is the exact motor operating temperature?"
    )

    assert result["answer"] == ABSTENTION_MESSAGE
    assert result["is_grounded"] is False
    assert result["sources"] == []
    assert len(result["retrieved_chunks"]) == 1


def test_generate_answer_rejects_unverified_citations(
    service,
    monkeypatch,
):
    generated_data = {
        "answer": "The motor requires regular inspection.",
        "insufficient_information": False,
        "citations": [
            {
                "source": "unknown-manual.md",
                "section": "Unknown Section",
            }
        ],
    }

    monkeypatch.setattr(
        service,
        "_get_client",
        lambda: mock_gemini_client(
            lambda **kwargs: mock_gemini_response(generated_data)
        ),
    )

    with pytest.raises(
        GenerationServiceError,
        match="no verifiable citations",
    ):
        service.generate_answer("How should I maintain a motor?")


def test_generate_answer_rejects_missing_citations(
    service,
    monkeypatch,
):
    generated_data = {
        "answer": "The motor requires regular inspection.",
        "insufficient_information": False,
        "citations": [],
    }

    monkeypatch.setattr(
        service,
        "_get_client",
        lambda: mock_gemini_client(
            lambda **kwargs: mock_gemini_response(generated_data)
        ),
    )

    with pytest.raises(
        GenerationServiceError,
        match="valid source citations",
    ):
        service.generate_answer("How should I maintain a motor?")


def test_generate_answer_rejects_empty_answer(
    service,
    monkeypatch,
):
    generated_data = {
        "answer": "   ",
        "insufficient_information": False,
        "citations": [
            {
                "source": "electric-motor-maintenance.md",
                "section": "Motor Overheating",
            }
        ],
    }

    monkeypatch.setattr(
        service,
        "_get_client",
        lambda: mock_gemini_client(
            lambda **kwargs: mock_gemini_response(generated_data)
        ),
    )

    with pytest.raises(
        GenerationServiceError,
        match="empty answer",
    ):
        service.generate_answer("How should I maintain a motor?")


def test_generate_answer_rejects_empty_question(service):
    with pytest.raises(ValueError, match="must not be empty"):
        service.generate_answer("   ")


def test_generate_answer_wraps_invalid_json(
    service,
    monkeypatch,
):
    monkeypatch.setattr(
        service,
        "_get_client",
        lambda: mock_gemini_client(
            lambda **kwargs: SimpleNamespace(
                text="This is not valid JSON"
            )
        ),
    )

    with pytest.raises(
        GenerationServiceError,
        match="Unable to generate a grounded answer",
    ):
        service.generate_answer("How should I maintain a motor?")


def test_generate_answer_wraps_gemini_errors(
    service,
    monkeypatch,
):
    def mock_generate_content(**kwargs):
        raise ConnectionError("Gemini unavailable")

    monkeypatch.setattr(
        service,
        "_get_client",
        lambda: mock_gemini_client(mock_generate_content),
    )

    with pytest.raises(
        GenerationServiceError,
        match="Unable to generate a grounded answer",
    ):
        service.generate_answer("How should I maintain a motor?")


def test_generate_answer_removes_duplicate_citations(
    service,
    monkeypatch,
):
    generated_data = {
        "answer": "Inspect motor cooling and ventilation.",
        "insufficient_information": False,
        "citations": [
            {
                "source": "electric-motor-maintenance.md",
                "section": "Motor Overheating",
            },
            {
                "source": "electric-motor-maintenance.md",
                "section": "Motor Overheating",
            },
        ],
    }

    monkeypatch.setattr(
        service,
        "_get_client",
        lambda: mock_gemini_client(
            lambda **kwargs: mock_gemini_response(generated_data)
        ),
    )

    result = service.generate_answer(
        "How should I maintain a motor?"
    )

    assert len(result["sources"]) == 1

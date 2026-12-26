
from unittest.mock import patch

from app.schemas.complaint import (
    ComplaintClassification,
    EquipmentCategory,
    ComplaintPriority,
)
from app.services.classification_service import ClassificationError


def mock_classification():
    return ComplaintClassification(
        category=EquipmentCategory.MECHANICAL,
        priority=ComplaintPriority.HIGH,
        reasoning="Overheating and smoke indicate a serious equipment safety issue.",
    )


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@patch(
    "app.api.complaints.classification_service.classify",
    return_value=mock_classification(),
)
def test_submit_complaint(mock_ai, client):
    response = client.post(
        "/api/v1/complaints",
        json={
            "description": "The main motor is overheating and producing smoke."
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] == 1
    assert data["category"] == "Mechanical"
    assert data["priority"] == "High"
    assert data["description"].startswith("The main motor")

    mock_ai.assert_called_once()


def test_retrieve_complaint_history(client):
    with patch(
        "app.api.complaints.classification_service.classify",
        return_value=mock_classification(),
    ):
        client.post(
            "/api/v1/complaints",
            json={
                "description": "The main motor is overheating and producing smoke."
            },
        )

    response = client.get("/api/v1/complaints")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["category"] == "Mechanical"


def test_retrieve_single_complaint(client):
    with patch(
        "app.api.complaints.classification_service.classify",
        return_value=mock_classification(),
    ):
        created = client.post(
            "/api/v1/complaints",
            json={
                "description": "The main motor is overheating and producing smoke."
            },
        )

    complaint_id = created.json()["id"]

    response = client.get(
        f"/api/v1/complaints/{complaint_id}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == complaint_id


def test_complaint_not_found(client):
    response = client.get("/api/v1/complaints/999")

    assert response.status_code == 404


def test_reject_invalid_complaint(client):
    response = client.post(
        "/api/v1/complaints",
        json={"description": "Bad"},
    )

    assert response.status_code == 422


def test_ai_service_failure(client):
    with patch(
        "app.api.complaints.classification_service.classify",
        side_effect=ClassificationError("Model unavailable"),
    ):
        response = client.post(
            "/api/v1/complaints",
            json={
                "description": "The pump is producing unusual vibration."
            },
        )

    assert response.status_code == 502
    assert response.json()["detail"] == "Model unavailable"

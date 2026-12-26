
import pytest
from pydantic import ValidationError

from app.schemas.complaint import (
    ComplaintCreate,
    ComplaintClassification,
    EquipmentCategory,
    ComplaintPriority,
)


def test_valid_complaint_request():
    complaint = ComplaintCreate(
        description="The motor is overheating during operation."
    )

    assert complaint.description.startswith("The motor")


def test_reject_short_complaint():
    with pytest.raises(ValidationError):
        ComplaintCreate(description="Bad")


def test_valid_classification():
    classification = ComplaintClassification(
        category=EquipmentCategory.MECHANICAL,
        priority=ComplaintPriority.HIGH,
        reasoning="The motor is overheating."
    )

    assert classification.category == EquipmentCategory.MECHANICAL
    assert classification.priority == ComplaintPriority.HIGH


def test_reject_invalid_category():
    with pytest.raises(ValidationError):
        ComplaintClassification(
            category="Plumbing",
            priority="High",
            reasoning="An equipment issue was reported."
        )


def test_reject_invalid_priority():
    with pytest.raises(ValidationError):
        ComplaintClassification(
            category="Mechanical",
            priority="Critical",
            reasoning="An equipment issue was reported."
        )

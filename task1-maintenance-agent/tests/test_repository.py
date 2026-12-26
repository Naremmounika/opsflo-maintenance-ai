
from app.repositories.complaint_repository import (
    create_complaint,
    get_all_complaints,
    get_complaint_by_id,
)
from app.schemas.complaint import (
    ComplaintClassification,
    EquipmentCategory,
    ComplaintPriority,
)


def test_create_and_retrieve_complaint(db_session):
    classification = ComplaintClassification(
        category=EquipmentCategory.MECHANICAL,
        priority=ComplaintPriority.HIGH,
        reasoning="Severe motor overheating requires urgent attention.",
    )

    complaint = create_complaint(
        db=db_session,
        description="The motor is overheating.",
        classification=classification,
    )

    assert complaint.id is not None
    assert complaint.category == "Mechanical"
    assert complaint.priority == "High"

    retrieved = get_complaint_by_id(
        db=db_session,
        complaint_id=complaint.id,
    )

    assert retrieved is not None
    assert retrieved.description == "The motor is overheating."


def test_retrieve_nonexistent_complaint(db_session):
    result = get_complaint_by_id(
        db=db_session,
        complaint_id=999,
    )

    assert result is None


def test_list_complaints_with_pagination(db_session):
    classification = ComplaintClassification(
        category=EquipmentCategory.SENSOR,
        priority=ComplaintPriority.MEDIUM,
        reasoning="Sensor readings are inconsistent and require inspection.",
    )

    for index in range(3):
        create_complaint(
            db=db_session,
            description=f"Sensor issue number {index}",
            classification=classification,
        )

    results = get_all_complaints(
        db=db_session,
        skip=0,
        limit=2,
    )

    assert len(results) == 2

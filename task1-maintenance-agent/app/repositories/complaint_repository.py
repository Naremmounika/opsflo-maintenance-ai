
from sqlalchemy.orm import Session

from app.models.complaint import Complaint
from app.schemas.complaint import ComplaintClassification


def create_complaint(
    db: Session,
    description: str,
    classification: ComplaintClassification,
) -> Complaint:
    complaint = Complaint(
        description=description,
        category=classification.category.value,
        priority=classification.priority.value,
        reasoning=classification.reasoning,
    )

    db.add(complaint)
    db.commit()
    db.refresh(complaint)

    return complaint


def get_complaint_by_id(
    db: Session,
    complaint_id: int,
) -> Complaint | None:
    return (
        db.query(Complaint)
        .filter(Complaint.id == complaint_id)
        .first()
    )


def get_all_complaints(
    db: Session,
    skip: int = 0,
    limit: int = 100,
) -> list[Complaint]:
    return (
        db.query(Complaint)
        .order_by(Complaint.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

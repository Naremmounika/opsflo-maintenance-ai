
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.complaint_repository import (
    create_complaint,
    get_all_complaints,
    get_complaint_by_id,
)
from app.schemas.complaint import (
    ComplaintCreate,
    ComplaintResponse,
)
from app.services.classification_service import (
    classification_service,
    ClassificationError,
)


router = APIRouter(
    prefix="/api/v1/complaints",
    tags=["Maintenance Complaints"],
)


def serialize_complaint(complaint):
    return ComplaintResponse(
        id=complaint.id,
        description=complaint.description,
        category=complaint.category,
        priority=complaint.priority,
        reasoning=complaint.reasoning,
        created_at=complaint.created_at.isoformat(),
    )


@router.post(
    "",
    response_model=ComplaintResponse,
    status_code=status.HTTP_201_CREATED,
)
def submit_complaint(
    request: ComplaintCreate,
    db: Session = Depends(get_db),
):
    try:
        classification = classification_service.classify(
            request.description
        )

        complaint = create_complaint(
            db=db,
            description=request.description,
            classification=classification,
        )

        return serialize_complaint(complaint)

    except ClassificationError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to process and save the complaint.",
        ) from exc


@router.get("", response_model=list[ComplaintResponse])
def list_complaints(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    if skip < 0 or limit < 1 or limit > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid pagination parameters.",
        )

    complaints = get_all_complaints(
        db=db,
        skip=skip,
        limit=limit,
    )

    return [
        serialize_complaint(complaint)
        for complaint in complaints
    ]


@router.get("/{complaint_id}", response_model=ComplaintResponse)
def retrieve_complaint(
    complaint_id: int,
    db: Session = Depends(get_db),
):
    complaint = get_complaint_by_id(
        db=db,
        complaint_id=complaint_id,
    )

    if complaint is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Complaint not found.",
        )

    return serialize_complaint(complaint)

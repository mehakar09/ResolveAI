
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.models.models import (
    SupportTicket,
    TicketResolution
)
from backend.app.schemas.resolution import (
    ResolutionCreate,
    ResolutionResponse
)

router = APIRouter(
    prefix="/resolutions",
    tags=["Ticket Resolutions"]
)


# CREATE RESOLUTION
@router.post("/", response_model=ResolutionResponse, status_code=201)
def create_resolution(
    resolution: ResolutionCreate,
    ticket_id: int,
    db: Session = Depends(get_db)
):
    ticket = db.query(SupportTicket).filter(
        SupportTicket.id == ticket_id
    ).first()

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Support ticket not found"
        )

    new_resolution = TicketResolution(
        ticket_id=ticket_id,
        **resolution.model_dump()
    )

    db.add(new_resolution)

    if resolution.resolution_status == "resolved":
        ticket.status = "resolved"
    elif resolution.resolution_status == "escalated":
        ticket.status = "escalated"

    try:
        db.commit()
        db.refresh(new_resolution)
        return new_resolution

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not save ticket resolution"
        )


# GET ALL RESOLUTIONS
@router.get("/", response_model=list[ResolutionResponse])
def get_resolutions(db: Session = Depends(get_db)):
    return (
        db.query(TicketResolution)
        .order_by(TicketResolution.created_at.desc())
        .all()
    )


# GET RESOLUTIONS FOR A TICKET
@router.get(
    "/ticket/{ticket_id}",
    response_model=list[ResolutionResponse]
)
def get_ticket_resolutions(
    ticket_id: int,
    db: Session = Depends(get_db)
):
    ticket = db.query(SupportTicket).filter(
        SupportTicket.id == ticket_id
    ).first()

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Support ticket not found"
        )

    return (
        db.query(TicketResolution)
        .filter(TicketResolution.ticket_id == ticket_id)
        .order_by(TicketResolution.created_at.desc())
        .all()
    )

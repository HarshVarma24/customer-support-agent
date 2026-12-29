from sys import prefix
from os import preadv
# pyrefly: ignore[missing-import]
from fastapi import APIRouter, Depends, HTTPException
# pyrefly: ignore[missing-import]
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.ticket import Ticket
from app.schemas.ticket import TicketCreate, TicketResponse, TicketStatusUpdate
from typing import Optional

router = APIRouter(prefix="/tickets", tags = ["Tickets"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/")
def create_ticket(ticket_data: TicketCreate, db: Session = Depends(get_db)):

    new_ticket = Ticket(
        customer_name = ticket_data.customer_name,
        customer_email = ticket_data.customer_email,
        subject = ticket_data.subject,
        description = ticket_data.description,
        category=ticket_data.category.value,
        order_id=ticket_data.order_id
    )

    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)

    return{
        "message": "Ticket created successfully",
        "ticket_id" : new_ticket.id,
        "status": new_ticket.status
    }

@router.get("/{ticket_id}", response_model=TicketResponse)
def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()

    if ticket is None:
        raise HTTPException(
            status_code = 404,
            detail = "Ticket not found"
        )
    return ticket

@router.get("/", response_model=list[TicketResponse])
def get_all_tickets(
    status: Optional[str] = None,
    category: Optional[str] = None,
    skip : int = 0, 
    limit: int = 10, 
    db: Session = Depends(get_db)
):

    query = db.query(Ticket)

    if status:
        query = query.filter(Ticket.status == status)

    if category:
        query = query.filter(Ticket.category == category)

    tickets = (query.offset(skip).limit(limit).all())
    return tickets

@router.patch("/{ticket_id}/status")
def update_ticket_status(
    ticket_id: int,
    status_data: TicketStatusUpdate,
    db: Session = Depends(get_db)
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()

    if ticket is None:
        raise HTTPException(
            status_code = 404,
            detail = "Ticket not found"
        )

    ticket.status = status_data.status

    db.commit()
    db.refresh(ticket)

    return {
        "message": "Ticket status updated successfully",
        "ticket_id": ticket.id,
        "status": ticket.status
        
    }


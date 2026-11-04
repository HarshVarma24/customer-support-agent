from sys import prefix
from os import preadv
# pyrefly: ignore[missing-import]
from fastapi import APIRouter, Depends, HTTPException
# pyrefly: ignore[missing-import]
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.ticket import Ticket
from app.schemas.ticket import TicketCreate, TicketResponse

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
        description = ticket_data.description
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
def get_all_tickets(skip : int = 0, limit: int = 10, db: Session = Depends(get_db)):

    tickets = (db.query(Ticket).offset(skip).limit(limit).all())
    return tickets


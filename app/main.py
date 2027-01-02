# pyrefly: ignore[missing-import]
from fastapi import FastAPI
from app.database import Base, engine
from app.models.ticket import Ticket
from app.routes.tickets import router as ticket_router
from app.routes.chat import router as chat_router
from app.models.refund_request import RefundRequest
from app.models.user import User

app = FastAPI(
    title="Customer Support Resolution Agent",
    description="AI-assisted customer support backend",
    version="1.0.0"
)
from app.models.order import Order
from app.models.return_policy import ReturnPolicy
Base.metadata.create_all(bind=engine)

app.include_router(ticket_router)
app.include_router(chat_router)

@app.get("/")
def home():
    return {"message": "Customer Support Agent API is running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

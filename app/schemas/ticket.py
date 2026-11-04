# pyrefly: ignore[missing-import]
from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime

class TicketCreate(BaseModel):
    customer_name: str
    customer_email: EmailStr
    subject: str
    description: str

class TicketResponse(BaseModel):
    id: int
    customer_name: str
    customer_email: EmailStr
    subject: str
    description: str
    status: str
    category: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
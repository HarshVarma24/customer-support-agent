# pyrefly: ignore[missing-import]
from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime
from enum import Enum
from typing import Optional

class TicketStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"

class TicketCategory(str, Enum):
    GENERAL = "general"
    ORDER = "order"
    RETURN = "return"
    REFUND = "refund"
    DAMAGED_PRODUCT = "damaged_product"

class TicketCreate(BaseModel):
    customer_name: str
    customer_email: EmailStr
    subject: str
    description: str
    category: TicketCategory = TicketCategory.GENERAL
    order_id: Optional[str] = None

class TicketStatusUpdate(BaseModel):
    status: TicketStatus

class TicketResponse(BaseModel):
    id: int
    customer_name: str
    customer_email: EmailStr
    subject: str
    description: str
    status: str
    category: str
    created_at: datetime
    order_id: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)





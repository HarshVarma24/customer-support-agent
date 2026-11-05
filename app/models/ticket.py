# pyrefly: ignore[missing-import]
from sqlalchemy import Column, Integer, String, Text, DateTime
# pyrefly: ignore[missing-import]
from sqlalchemy.sql import func
from app.database import Base


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)

    customer_name = Column(String(100), nullable=False)
    customer_email = Column(String(150), nullable=False)

    subject = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)

    status = Column(String(30), default="open")
    category = Column(String(50), default="general")

    created_at = Column(
        DateTime,
        server_default=func.now()
    )
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database import Base


class RefundRequest(Base):
    __tablename__ = "refund_requests"

    id = Column(Integer, primary_key=True, index=True)

    order_id = Column(
        String(50),
        ForeignKey("orders.order_id"),
        nullable=False
    )

    thread_id = Column(String(100), nullable=False, index=True)
    status = Column(String(30), default="pending", nullable=False)
    reason = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    reviewed_at = Column(DateTime, nullable=True)
    operation_id = Column(String(255), unique=True, nullable=False)

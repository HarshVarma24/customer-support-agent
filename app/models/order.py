from sqlalchemy import Column, Integer, String, Numeric, Date, DateTime
from sqlalchemy.sql import func
from app.database import Base

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(String(50), unique=True, nullable=False)
    product = Column(String(150), nullable=False)
    category = Column(String(50), nullable=False)
    status = Column(String(30), default="pending", nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    delivery_date = Column(Date, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    
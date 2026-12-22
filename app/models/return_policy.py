from sqlalchemy import Column, Integer, String, Boolean, Text
from app.database import Base


class ReturnPolicy(Base):
    __tablename__ = "return_policies"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(50), unique=True, nullable=False)
    return_period = Column(Integer, nullable=False)
    refund_available = Column(Boolean, default=True, nullable=False)
    conditions = Column(Text, nullable=False)
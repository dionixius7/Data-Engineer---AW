"""
app/models/staging/dim_addresses.py
=====================================
L2 dimension table for customer addresses.
City and province are normalised to title-case.
"""

from sqlalchemy import Column, ForeignKey, Integer, String, func
from sqlalchemy.dialects.mysql import TIMESTAMP
from app.models.base import Base


class DimAddresses(Base):
    __tablename__ = "dim_addresses"

    id          = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("dim_customers.customer_id"), nullable=False)
    address     = Column(String(500))
    city        = Column(String(100))      
    province    = Column(String(100))      
    created_at  = Column(TIMESTAMP)
    updated_at  = Column(TIMESTAMP, onupdate=func.now(), default=func.now())

    def __repr__(self) -> str:
        return f"<DimAddresses id={self.id} customer_id={self.customer_id} city={self.city!r}>"

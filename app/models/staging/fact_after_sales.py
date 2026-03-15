"""
app/models/staging/fact_after_sales.py
========================================
L2 fact table for after-sales service records.
`vin_exists` is 0 when the VIN has no matching sales record (orphan).
"""

from sqlalchemy import Column, Date, ForeignKey, Integer, SmallInteger, String, func
from sqlalchemy.dialects.mysql import TIMESTAMP
from app.models.base import Base


class FactAfterSales(Base):
    __tablename__ = "fact_after_sales"

    service_ticket = Column(String(50), primary_key=True)
    vin            = Column(String(50), nullable=False)
    customer_id    = Column(Integer, ForeignKey("dim_customers.customer_id"), nullable=False)
    model          = Column(String(100), nullable=False)
    service_date   = Column(Date, nullable=False)
    service_type   = Column(String(20), nullable=False)   # BP | PM | GR
    vin_exists     = Column(SmallInteger, nullable=False, default=1)
    created_at     = Column(TIMESTAMP)
    updated_at     = Column(TIMESTAMP, onupdate=func.now(), default=func.now())

    def __repr__(self) -> str:
        return (
            f"<FactAfterSales ticket={self.service_ticket!r} "
            f"vin={self.vin!r} vin_exists={self.vin_exists}>"
        )

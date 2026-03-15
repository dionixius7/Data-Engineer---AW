"""
app/models/raw/after_sales_raw.py
==================================
ORM model for the L1 raw after-sales service table.
"""

from sqlalchemy import Column, Date, Integer, String
from sqlalchemy.dialects.mysql import TIMESTAMP
from app.models.base import Base


class AfterSalesRaw(Base):
    __tablename__ = "after_sales_raw"

    service_ticket = Column(String(50), primary_key=True)
    vin            = Column(String(50))
    customer_id    = Column(Integer)
    model          = Column(String(100))
    service_date   = Column(Date)
    service_type   = Column(String(20))   # BP | PM | GR
    created_at     = Column(TIMESTAMP)

    def __repr__(self) -> str:
        return (
            f"<AfterSalesRaw ticket={self.service_ticket!r} "
            f"vin={self.vin!r} type={self.service_type!r}>"
        )

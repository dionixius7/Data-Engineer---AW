"""
app/models/raw/sales_raw.py
============================
ORM model for the L1 raw sales table.
`price` is VARCHAR because the source stores Indonesian dot-notation strings.
"""

from sqlalchemy import Column, Date, Integer, String
from sqlalchemy.dialects.mysql import TIMESTAMP
from app.models.base import Base


class SalesRaw(Base):
    __tablename__ = "sales_raw"

    vin          = Column(String(50),  primary_key=True)
    customer_id  = Column(Integer)
    model        = Column(String(100))
    invoice_date = Column(Date)
    price        = Column(String(50))  # e.g. "350.000.000"  – Indonesian format
    created_at   = Column(TIMESTAMP)

    def __repr__(self) -> str:
        return f"<SalesRaw vin={self.vin!r} model={self.model!r} price={self.price!r}>"

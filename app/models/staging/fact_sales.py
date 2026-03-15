"""
app/models/staging/fact_sales.py
==================================
L2 fact table for vehicle sales.
`price` is stored as DECIMAL (converted from Indonesian dot-notation string).
`price_class` is derived during cleaning.
`is_duplicate` flags potential duplicate transactions.
"""

from sqlalchemy import Column, Date, Enum, ForeignKey, Integer, Numeric, SmallInteger, String, func
from sqlalchemy.dialects.mysql import TIMESTAMP
from app.models.base import Base


class FactSales(Base):
    __tablename__ = "fact_sales"

    vin          = Column(String(50), primary_key=True)
    customer_id  = Column(Integer, ForeignKey("dim_customers.customer_id"), nullable=False)
    model        = Column(String(100), nullable=False)
    invoice_date = Column(Date, nullable=False)
    price        = Column(Numeric(18, 2), nullable=False)
    price_class  = Column(
        Enum("LOW", "MEDIUM", "HIGH", "OUT_OF_RANGE"),
        nullable=False
    )
    is_duplicate = Column(SmallInteger, nullable=False, default=0)
    created_at   = Column(TIMESTAMP)
    updated_at   = Column(TIMESTAMP, onupdate=func.now(), default=func.now())

    def __repr__(self) -> str:
        return (
            f"<FactSales vin={self.vin!r} model={self.model!r} "
            f"price={self.price} class={self.price_class}>"
        )

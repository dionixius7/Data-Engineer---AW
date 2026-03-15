"""
app/models/staging/dim_customers.py
=====================================
L2 dimension table for customers.
DOB is standardised to DATE; customer_type distinguishes
individuals from corporate entities.
"""

from sqlalchemy import Column, Date, Enum, Integer, String, func
from sqlalchemy.dialects.mysql import TIMESTAMP
from app.models.base import Base


class DimCustomers(Base):
    __tablename__ = "dim_customers"

    customer_id   = Column(Integer, primary_key=True)
    name          = Column(String(255), nullable=False)
    dob           = Column(Date)                          # NULL when unparseable
    customer_type = Column(
        Enum("INDIVIDUAL", "CORPORATE", "UNKNOWN"),
        nullable=False, default="UNKNOWN"
    )
    dob_flag      = Column(String(20), nullable=False, default="NULL")
                   # VALID | SUSPECT_OLD | SUSPECT_FUTURE | INVALID_FORMAT | NULL
    created_at    = Column(TIMESTAMP)
    updated_at    = Column(TIMESTAMP, onupdate=func.now(), default=func.now())

    def __repr__(self) -> str:
        return (
            f"<DimCustomers id={self.customer_id} name={self.name!r} "
            f"type={self.customer_type} dob_flag={self.dob_flag!r}>"
        )

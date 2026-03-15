"""
app/models/raw/customers_raw.py
================================
ORM model for the L1 raw customers table.
Data is stored exactly as received – no type coercion.
"""

from sqlalchemy import Column, Integer, String
from sqlalchemy.dialects.mysql import TIMESTAMP
from app.models.base import Base


class CustomersRaw(Base):
    __tablename__ = "customers_raw"

    # No single-column PK defined in raw layer;
    # use id as a logical identifier only.
    id         = Column(Integer,  primary_key=True)
    name       = Column(String(255))
    dob        = Column(String(50))    # raw string – may be any date format
    created_at = Column(TIMESTAMP)

    def __repr__(self) -> str:
        return f"<CustomersRaw id={self.id} name={self.name!r}>"

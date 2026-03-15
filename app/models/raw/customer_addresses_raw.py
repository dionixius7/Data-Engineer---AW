"""
app/models/raw/customer_addresses_raw.py
=========================================
ORM model for the L1 raw customer-addresses table.
Rows are appended by the daily CSV ingestion pipeline.
`source_file` and `loaded_at` allow auditing each pipeline run.
"""

from sqlalchemy import Column, Integer, String
from sqlalchemy.dialects.mysql import TIMESTAMP
from app.models.base import Base


class CustomerAddressesRaw(Base):
    __tablename__ = "customer_addresses_raw"

    id          = Column(Integer,  primary_key=True)
    customer_id = Column(Integer)
    address     = Column(String(500))
    city        = Column(String(100))
    province    = Column(String(100))
    created_at  = Column(TIMESTAMP)
    source_file = Column(String(255))   # original CSV filename
    loaded_at   = Column(TIMESTAMP)     # pipeline execution timestamp

    def __repr__(self) -> str:
        return f"<CustomerAddressesRaw id={self.id} customer_id={self.customer_id}>"

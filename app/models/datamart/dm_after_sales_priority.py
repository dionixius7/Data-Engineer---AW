"""
app/models/datamart/dm_after_sales_priority.py
================================================
L3 datamart: after-sales service count and priority per VIN per year.
Rebuilt daily by the datamart service.
"""

from sqlalchemy import Column, Integer, String, Text, func
from sqlalchemy.dialects.mysql import TIMESTAMP
from app.models.base import Base


class DmAfterSalesPriority(Base):
    __tablename__ = "dm_after_sales_priority"

    id            = Column(Integer, primary_key=True, autoincrement=True)
    periode       = Column(String(4),   nullable=False)   # YYYY
    vin           = Column(String(50),  nullable=False)
    customer_name = Column(String(255))
    address       = Column(Text)
    count_service = Column(Integer, nullable=False, default=0)
    priority      = Column(String(5),   nullable=False)   # HIGH | MED | LOW
    updated_at    = Column(TIMESTAMP, onupdate=func.now(), default=func.now())

    def __repr__(self) -> str:
        return (
            f"<DmAfterSalesPriority periode={self.periode!r} "
            f"vin={self.vin!r} priority={self.priority!r}>"
        )

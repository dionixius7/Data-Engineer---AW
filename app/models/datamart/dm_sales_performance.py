"""
app/models/datamart/dm_sales_performance.py
=============================================
L3 datamart: sales performance aggregated by period / class / model.
Rebuilt daily by the datamart service.
"""

from sqlalchemy import Column, Integer, Numeric, String, func
from sqlalchemy.dialects.mysql import TIMESTAMP
from app.models.base import Base


class DmSalesPerformance(Base):
    __tablename__ = "dm_sales_performance"

    id           = Column(Integer, primary_key=True, autoincrement=True)
    periode      = Column(String(7),   nullable=False)   # YYYY-MM
    class_       = Column("class", String(15), nullable=False)   # LOW | MEDIUM | HIGH
    model        = Column(String(100), nullable=False)
    total        = Column(Numeric(20, 2), nullable=False)
    record_count = Column(Integer, nullable=False, default=0)
    updated_at   = Column(TIMESTAMP, onupdate=func.now(), default=func.now())

    def __repr__(self) -> str:
        return (
            f"<DmSalesPerformance periode={self.periode!r} "
            f"class={self.class_!r} model={self.model!r} total={self.total}>"
        )

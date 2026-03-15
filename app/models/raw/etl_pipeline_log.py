"""
app/models/raw/etl_pipeline_log.py
====================================
Audit log for every ETL pipeline execution.
"""

from sqlalchemy import Column, Enum, Integer, String, Text
from sqlalchemy.dialects.mysql import TIMESTAMP
from app.models.base import Base


class EtlPipelineLog(Base):
    __tablename__ = "etl_pipeline_log"

    id                = Column(Integer, primary_key=True, autoincrement=True)
    pipeline_name     = Column(String(100), nullable=False)
    source_file       = Column(String(255))
    status            = Column(Enum("STARTED", "SUCCESS", "FAILED"), nullable=False)
    records_processed = Column(Integer, default=0)
    error_message     = Column(Text)
    started_at        = Column(TIMESTAMP, nullable=False)
    completed_at      = Column(TIMESTAMP)

    def __repr__(self) -> str:
        return (
            f"<EtlPipelineLog id={self.id} pipeline={self.pipeline_name!r} "
            f"status={self.status!r}>"
        )

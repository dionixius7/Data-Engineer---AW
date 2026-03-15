"""
app/controllers/cleaning_controller.py
========================================
Task 2a – Cleaning Controller

Orchestrates the L1 → L2 cleaning pipeline for all raw tables.
Delegates the actual transformation logic to DataCleaningService.
"""

from app.services.data_cleaning_service import DataCleaningService
from app.utils.logger import get_logger

logger = get_logger(__name__)


class CleaningController:
    """
    Runs data cleaning for all raw tables in dependency order:
      customers  →  addresses  →  sales  →  after_sales

    Order matters:
    - dim_customers must exist before fact_sales (FK constraint).
    - fact_sales must exist before fact_after_sales (VIN lookup).
    """

    def __init__(self) -> None:
        self._service = DataCleaningService()

    def run(self) -> dict:
        """
        Execute the full cleaning pipeline.
        Returns a summary dict with row counts per table.
        """
        logger.info("=== Starting data cleaning pipeline ===")
        summary = self._service.clean_all()
        logger.info("=== Data cleaning complete: %s ===", summary)
        return summary

    def run_customers(self) -> int:
        logger.info("Running customer cleaning only …")
        return self._service.clean_customers()

    def run_addresses(self) -> int:
        logger.info("Running address cleaning only …")
        return self._service.clean_addresses()

    def run_sales(self) -> int:
        logger.info("Running sales cleaning only …")
        return self._service.clean_sales()

    def run_after_sales(self) -> int:
        logger.info("Running after-sales cleaning only …")
        return self._service.clean_after_sales()

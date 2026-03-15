"""
app/controllers/report_controller.py
======================================
Task 2b – Report Controller

Orchestrates the L2 → L3 datamart build and retrieves results for display.
The view layer (report_view.py) is responsible for rendering the data.
"""

from typing import List

from app.services.datamart_service import DatamartService
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ReportController:
    """
    Triggers datamart rebuilds and returns query results as
    plain list-of-dicts (view-agnostic).
    """

    def __init__(self) -> None:
        self._service = DatamartService()

    def build_and_fetch_all(self) -> dict:
        """
        Rebuild both datamarts then return their contents.
        Returns:
            {
                "sales_performance":    [...],
                "after_sales_priority": [...],
            }
        """
        logger.info("=== Building datamarts ===")
        build_summary = self._service.build_all()
        logger.info("Build summary: %s", build_summary)

        return {
            "sales_performance":    self._service.fetch_sales_performance(),
            "after_sales_priority": self._service.fetch_after_sales_priority(),
        }

    def build_sales_performance(self) -> List[dict]:
        """Rebuild and return dm_sales_performance rows."""
        self._service.build_sales_performance()
        return self._service.fetch_sales_performance()

    def build_after_sales_priority(self) -> List[dict]:
        """Rebuild and return dm_after_sales_priority rows."""
        self._service.build_after_sales_priority()
        return self._service.fetch_after_sales_priority()

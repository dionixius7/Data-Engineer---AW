"""
app/controllers/datalanding_controller.py
==========================================
Task 1 – Datalanding Controller

Orchestrates the daily CSV → raw table pipeline:
1. Scan the configured CSV folder for files matching the pattern.
2. Skip files that were already successfully processed.
3. Delegate each new file to CsvIngestionService.
4. Return a summary of what was processed.
"""

from typing import List, Optional

from app.services.csv_ingestion_service import CsvIngestionService
from app.utils.file_handler import list_csv_files, today_csv_path
from app.utils.logger import get_logger

logger = get_logger(__name__)


class DatalandingController:
    """
    Entry point for the datalanding task.
    Typically called once per day by the scheduler or main.py.
    """

    def __init__(self) -> None:
        self._service = CsvIngestionService()

    def run_today(self, folder: Optional[str] = None) -> dict:
        """
        Process only today's CSV file.
        Returns a status dict.
        """
        path = today_csv_path(folder)
        if path is None:
            logger.warning("Today's CSV file not found in folder: %s", folder)
            return {"status": "skipped", "reason": "file_not_found", "rows": 0}

        return self._process_file(path)

    def run_backfill(self, folder: Optional[str] = None) -> List[dict]:
        """
        Process ALL unprocessed CSV files found in the folder (chronological order).
        Useful for first-time setup or recovery after an outage.
        Returns a list of status dicts, one per file.
        """
        files = list_csv_files(folder)
        if not files:
            logger.info("No CSV files found for backfill.")
            return []

        results = []
        for filepath, file_date in files:
            import os
            filename = os.path.basename(filepath)
            if self._service.is_already_processed(filename):
                logger.info("Skipping already-processed file: %s", filename)
                results.append({"file": filename, "status": "skipped", "rows": 0})
                continue
            results.append(self._process_file(filepath))

        return results

    # ──────────────────────────────────────────────────────────────────
    # Private helpers
    # ──────────────────────────────────────────────────────────────────

    def _process_file(self, filepath: str) -> dict:
        import os
        filename = os.path.basename(filepath)
        try:
            rows = self._service.ingest(filepath)
            return {"file": filename, "status": "success", "rows": rows}
        except Exception as exc:
            return {"file": filename, "status": "failed", "error": str(exc), "rows": 0}

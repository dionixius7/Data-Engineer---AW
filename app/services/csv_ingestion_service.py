"""
app/services/csv_ingestion_service.py
=======================================
Task 1 – Datalanding

Reads a daily customer_addresses_YYYYMMDD.csv file and ingests it into
the `customer_addresses_raw` MySQL table.

Key behaviours
--------------
* Idempotent  – if the same file is submitted twice, existing rows for that
  source_file are deleted before re-inserting (safe to re-run on failure).
* Audited     – every run writes a row to `etl_pipeline_log`.
* Validated   – required columns are checked before any insert happens.
"""

import os
from datetime import datetime
from typing import Optional

import pandas as pd

from app.utils.db_connector import DatabaseConnector
from app.utils.file_handler import extract_date_from_filename
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Columns that must be present in the CSV
REQUIRED_COLUMNS = {"id", "customer_id", "address", "city", "province", "created_at"}


class CsvIngestionService:
    """Handles end-to-end ingestion of a single daily CSV file."""

    def ingest(self, filepath: str) -> int:
        """
        Ingest a single CSV file into customer_addresses_raw.

        Returns the number of rows inserted.
        Raises ValueError on validation failure.
        Raises RuntimeError on database failure (after logging).
        """
        filename   = os.path.basename(filepath)
        started_at = datetime.now()
        log_id     = self._log_start(filename, started_at)

        try:
            df = self._read_csv(filepath)
            self._validate_columns(df, filepath)
            df = self._transform(df, filename)
            rows = self._upsert(df, filename)
            self._log_success(log_id, rows)
            logger.info("[%s] ingested %d rows successfully.", filename, rows)
            return rows

        except Exception as exc:
            self._log_failure(log_id, str(exc))
            logger.error("[%s] ingestion failed: %s", filename, exc)
            raise

    def is_already_processed(self, filename: str) -> bool:
        """Return True if this file has already been successfully ingested."""
        rows = DatabaseConnector.execute(
            """
            SELECT COUNT(*) AS cnt
            FROM   etl_pipeline_log
            WHERE  source_file    = :fname
              AND  status         = 'SUCCESS'
              AND  pipeline_name  = 'csv_ingestion'
            """,
            params={"fname": filename},
            fetch=True,
        )
        return rows[0]["cnt"] > 0

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _read_csv(self, filepath: str) -> pd.DataFrame:
        df = pd.read_csv(filepath, dtype=str, keep_default_na=False)
        df.columns = [c.strip().lower() for c in df.columns]
        logger.debug("Read %d rows from %s", len(df), filepath)
        return df

    def _validate_columns(self, df: pd.DataFrame, filepath: str) -> None:
        missing = REQUIRED_COLUMNS - set(df.columns)
        if missing:
            raise ValueError(
                f"CSV {filepath!r} is missing required columns: {missing}"
            )

    def _transform(self, df: pd.DataFrame, source_file: str) -> pd.DataFrame:
        """
        Light transformations before loading into raw table:
        - Parse created_at to datetime
        - Attach audit columns
        """
        df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
        df["source_file"] = source_file
        df["loaded_at"]   = datetime.now()

        # Cast id / customer_id to int where possible; keep NaN as None
        for col in ("id", "customer_id"):
            df[col] = pd.to_numeric(df[col], errors="coerce")

        return df

    def _upsert(self, df: pd.DataFrame, source_file: str) -> int:
        """
        Delete any prior rows for this source_file then bulk-insert the
        new batch.  Wrapped in a single transaction for atomicity.
        """
        engine = DatabaseConnector.get_engine()
        with engine.begin() as conn:
            from sqlalchemy import text
            conn.execute(
                text("DELETE FROM customer_addresses_raw WHERE source_file = :fname"),
                {"fname": source_file},
            )

            records = df.where(pd.notna(df), None).to_dict(orient="records")
            if records:
                conn.execute(
                    text(
                        """
                        INSERT INTO customer_addresses_raw
                            (id, customer_id, address, city, province,
                             created_at, source_file, loaded_at)
                        VALUES
                            (:id, :customer_id, :address, :city, :province,
                             :created_at, :source_file, :loaded_at)
                        """
                    ),
                    records,
                )
        return len(records)

    # ------------------------------------------------------------------
    # ETL log helpers
    # ------------------------------------------------------------------

    def _log_start(self, filename: str, started_at: datetime) -> int:
        DatabaseConnector.execute(
            """
            INSERT INTO etl_pipeline_log
                (pipeline_name, source_file, status, records_processed,
                 error_message, started_at)
            VALUES
                ('csv_ingestion', :fname, 'STARTED', 0, NULL, :started_at)
            """,
            params={"fname": filename, "started_at": started_at},
        )
        rows = DatabaseConnector.execute(
            "SELECT LAST_INSERT_ID() AS id", fetch=True
        )
        return rows[0]["id"]

    def _log_success(self, log_id: int, records: int) -> None:
        DatabaseConnector.execute(
            """
            UPDATE etl_pipeline_log
            SET    status = 'SUCCESS',
                   records_processed = :records,
                   completed_at = NOW()
            WHERE  id = :log_id
            """,
            params={"log_id": log_id, "records": records},
        )

    def _log_failure(self, log_id: int, error_message: str) -> None:
        DatabaseConnector.execute(
            """
            UPDATE etl_pipeline_log
            SET    status = 'FAILED',
                   error_message = :msg,
                   completed_at  = NOW()
            WHERE  id = :log_id
            """,
            params={"log_id": log_id, "msg": error_message[:65535]},
        )

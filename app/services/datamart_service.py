"""
app/services/datamart_service.py
==================================
Task 2b – Datamart Build

Builds the two L3 datamart tables from the L2 staging tables.
Both jobs are designed to run daily (full rebuild / truncate-and-reload).

dm_sales_performance
---------------------
  Columns : periode (YYYY-MM), class, model, total, record_count
  Source  : fact_sales (is_duplicate = 0)

dm_after_sales_priority
------------------------
  Columns : periode (YYYY), vin, customer_name, address, count_service, priority
  Source  : fact_after_sales ⋈ dim_customers ⋈ dim_addresses
"""

from app.utils.db_connector import DatabaseConnector
from app.utils.logger import get_logger

logger = get_logger(__name__)


class DatamartService:

    # ──────────────────────────────────────────────────────────────────
    # dm_sales_performance
    # ──────────────────────────────────────────────────────────────────

    _SQL_BUILD_SALES_PERF = """
        INSERT INTO dm_sales_performance (periode, `class`, model, total, record_count)
        SELECT
            DATE_FORMAT(fs.invoice_date, '%Y-%m')  AS periode,
            fs.price_class                         AS class,
            fs.model,
            SUM(fs.price)                          AS total,
            COUNT(fs.vin)                          AS record_count
        FROM fact_sales fs
        WHERE fs.is_duplicate = 0
        GROUP BY
            DATE_FORMAT(fs.invoice_date, '%Y-%m'),
            fs.price_class,
            fs.model
        ORDER BY
            periode ASC,
            class   ASC,
            model   ASC
    """

    def build_sales_performance(self) -> int:
        """Rebuild dm_sales_performance. Returns rows inserted."""
        logger.info("Building dm_sales_performance …")
        DatabaseConnector.execute("TRUNCATE TABLE dm_sales_performance")
        rows = DatabaseConnector.execute(self._SQL_BUILD_SALES_PERF)
        logger.info("dm_sales_performance: %d rows inserted.", rows)
        return rows

    # ──────────────────────────────────────────────────────────────────
    # dm_after_sales_priority
    # ──────────────────────────────────────────────────────────────────

    _SQL_BUILD_AFTER_SALES = """
        INSERT INTO dm_after_sales_priority
            (periode, vin, customer_name, address, count_service, priority)
        SELECT
            DATE_FORMAT(fas.service_date, '%Y')       AS periode,
            fas.vin,
            dc.name                                   AS customer_name,
            COALESCE(
                CONCAT_WS(', ', da.address, da.city, da.province),
                'Alamat tidak tersedia'
            )                                         AS address,
            COUNT(fas.service_ticket)                 AS count_service,
            CASE
                WHEN COUNT(fas.service_ticket) > 10             THEN 'HIGH'
                WHEN COUNT(fas.service_ticket) BETWEEN 5 AND 10 THEN 'MED'
                ELSE                                                 'LOW'
            END                                       AS priority
        FROM fact_after_sales fas
        LEFT JOIN dim_customers dc ON fas.customer_id = dc.customer_id
        LEFT JOIN (
            SELECT customer_id, address, city, province
            FROM (
                SELECT customer_id, address, city, province,
                       ROW_NUMBER() OVER (
                           PARTITION BY customer_id
                           ORDER BY     created_at DESC
                       ) AS rn
                FROM  dim_addresses
            ) ranked
            WHERE rn = 1
        ) da ON fas.customer_id = da.customer_id
        GROUP BY
            DATE_FORMAT(fas.service_date, '%Y'),
            fas.vin,
            dc.name,
            da.address,
            da.city,
            da.province
        ORDER BY
            periode       ASC,
            count_service DESC
    """

    def build_after_sales_priority(self) -> int:
        """Rebuild dm_after_sales_priority. Returns rows inserted."""
        logger.info("Building dm_after_sales_priority …")
        DatabaseConnector.execute("TRUNCATE TABLE dm_after_sales_priority")
        rows = DatabaseConnector.execute(self._SQL_BUILD_AFTER_SALES)
        logger.info("dm_after_sales_priority: %d rows inserted.", rows)
        return rows

    # ──────────────────────────────────────────────────────────────────
    # Convenience: run both
    # ──────────────────────────────────────────────────────────────────

    def build_all(self) -> dict:
        """Build all datamarts. Returns a summary dict."""
        return {
            "dm_sales_performance":    self.build_sales_performance(),
            "dm_after_sales_priority": self.build_after_sales_priority(),
        }

    # ──────────────────────────────────────────────────────────────────
    # Query helpers (used by controllers to fetch results for display)
    # ──────────────────────────────────────────────────────────────────

    def fetch_sales_performance(self) -> list:
        return DatabaseConnector.execute(
            """
            SELECT periode, `class`, model, total, record_count
            FROM   dm_sales_performance
            ORDER  BY periode, `class`, model
            """,
            fetch=True,
        )

    def fetch_after_sales_priority(self) -> list:
        return DatabaseConnector.execute(
            """
            SELECT periode, vin, customer_name, address, count_service, priority
            FROM   dm_after_sales_priority
            ORDER  BY periode, count_service DESC, vin
            """,
            fetch=True,
        )

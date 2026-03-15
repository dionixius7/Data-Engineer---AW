"""
app/services/data_cleaning_service.py
=======================================
Task 2a – Data Cleaning

Reads each raw table, applies transformations, and upserts the cleaned
records into the corresponding L2 staging tables.

Issues addressed
----------------
customers_raw
  ✓ DOB: multiple date formats → ISO DATE (YYYY-MM-DD)
  ✓ DOB 1900-01-01 or future → flagged SUSPECT_OLD / SUSPECT_FUTURE
  ✓ Corporate names (PT, CV, UD …) → customer_type = CORPORATE
  ✓ NULL DOB for corporates → kept as NULL, flagged NULL

sales_raw
  ✓ price with Indonesian dot notation → DECIMAL
  ✓ Derived price_class (LOW / MEDIUM / HIGH / OUT_OF_RANGE)
  ✓ Potential duplicate detection (same customer + model + date)

after_sales_raw
  ✓ VIN existence check against fact_sales → vin_exists flag
"""

from datetime import date, datetime
from typing import Optional, Tuple

import pandas as pd
from sqlalchemy import text

from app.utils.db_connector import DatabaseConnector
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Corporate name prefixes (case-insensitive)
_CORPORATE_PREFIXES = ("PT ", "CV ", "UD ", "YAYASAN ", "KOPERASI ", "FIRMA ", "PERSEROAN ")

# DOB formats tried in order – most common first
_DOB_FORMATS = ["%Y-%m-%d", "%Y/%m/%d", "%d/%m/%Y", "%d-%m-%Y"]


# ─────────────────────────────────────────────────────────────────────────────
# helper functions
# ─────────────────────────────────────────────────────────────────────────────

def parse_dob(raw: Optional[str]) -> Tuple[Optional[date], str]:
    """
    Try every known DOB format.
    Returns (parsed_date_or_None, flag).

    Flag values:
      VALID           – parsed, reasonable date
      SUSPECT_OLD     – year < 1924 (>100 years ago)
      SUSPECT_FUTURE  – date is in the future
      INVALID_FORMAT  – string present but no format matched
      NULL            – empty / NULL input
    """
    if not raw or str(raw).strip().upper() in ("NULL", "N/A", "NONE", ""):
        return None, "NULL"

    raw = str(raw).strip()
    today = date.today()

    for fmt in _DOB_FORMATS:
        try:
            parsed = datetime.strptime(raw, fmt).date()
            if parsed.year < 1924:
                return parsed, "SUSPECT_OLD"
            if parsed > today:
                return parsed, "SUSPECT_FUTURE"
            return parsed, "VALID"
        except ValueError:
            continue

    return None, "INVALID_FORMAT"


def detect_customer_type(name: Optional[str]) -> str:
    """Return 'CORPORATE', 'INDIVIDUAL', or 'UNKNOWN'."""
    if not name:
        return "UNKNOWN"
    upper = str(name).strip().upper()
    for prefix in _CORPORATE_PREFIXES:
        if upper.startswith(prefix):
            return "CORPORATE"
    return "INDIVIDUAL"


def parse_indonesian_price(raw: Optional[str]) -> Optional[float]:
    """
    Convert Indonesian thousand-separator string to float.
    '350.000.000' → 350000000.0
    Returns None on failure.
    """
    if not raw or str(raw).strip() == "":
        return None
    try:
        return float(str(raw).strip().replace(".", "").replace(",", "."))
    except ValueError:
        return None


def classify_price(price: Optional[float]) -> str:
    """Assign LOW / MEDIUM / HIGH / OUT_OF_RANGE label."""
    if price is None:
        return "OUT_OF_RANGE"
    if 100_000_000 <= price <= 250_000_000:
        return "LOW"
    if 250_000_001 <= price <= 400_000_000:
        return "MEDIUM"
    if price > 400_000_000:
        return "HIGH"
    return "OUT_OF_RANGE"


# ─────────────────────────────────────────────────────────────────────────────
# Service class
# ─────────────────────────────────────────────────────────────────────────────

class DataCleaningService:

    def clean_customers(self) -> int:
        """Clean customers_raw → dim_customers. Returns rows upserted."""
        logger.info("Cleaning customers_raw → dim_customers …")
        rows = DatabaseConnector.execute(
            "SELECT id, name, dob, created_at FROM customers_raw", fetch=True
        )

        records = []
        for row in rows:
            dob_parsed, dob_flag = parse_dob(row["dob"])
            ctype = detect_customer_type(row["name"])
            records.append({
                "customer_id":   row["id"],
                "name":          (row["name"] or "").strip(),
                "dob":           dob_parsed,
                "customer_type": ctype,
                "dob_flag":      dob_flag,
                "created_at":    row["created_at"],
            })

        if not records:
            logger.warning("No rows found in customers_raw.")
            return 0

        with DatabaseConnector.get_engine().begin() as conn:
            conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
            conn.execute(text("TRUNCATE TABLE dim_customers"))
            conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
            conn.execute(
                text(
                    """
                    INSERT INTO dim_customers
                        (customer_id, name, dob, customer_type, dob_flag, created_at)
                    VALUES
                        (:customer_id, :name, :dob, :customer_type, :dob_flag, :created_at)
                    """
                ),
                records,
            )

        logger.info("dim_customers: %d rows loaded.", len(records))
        return len(records)

    def clean_addresses(self) -> int:
        """Clean customer_addresses_raw → dim_addresses. Returns rows upserted."""
        logger.info("Cleaning customer_addresses_raw → dim_addresses …")
        rows = DatabaseConnector.execute(
            """
            SELECT r.id, r.customer_id, r.address, r.city, r.province, r.created_at
            FROM   customer_addresses_raw r
            INNER JOIN (
                SELECT id, MAX(created_at) AS latest
                FROM   customer_addresses_raw
                GROUP  BY id
            ) m ON r.id = m.id AND r.created_at = m.latest
            """,
            fetch=True,
        )

        records = []
        for row in rows:
            records.append({
                "id":          row["id"],
                "customer_id": row["customer_id"],
                "address":     (row["address"] or "").strip(),
                "city":        (row["city"] or "").strip().title(),     # normalise casing
                "province":    (row["province"] or "").strip().title(),
                "created_at":  row["created_at"],
            })

        if not records:
            logger.warning("No rows found in customer_addresses_raw.")
            return 0

        with DatabaseConnector.get_engine().begin() as conn:
            conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
            conn.execute(text("TRUNCATE TABLE dim_addresses"))
            conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
            conn.execute(
                text(
                    """
                    INSERT INTO dim_addresses
                        (id, customer_id, address, city, province, created_at)
                    VALUES
                        (:id, :customer_id, :address, :city, :province, :created_at)
                    """
                ),
                records,
            )

        logger.info("dim_addresses: %d rows loaded.", len(records))
        return len(records)

    def clean_sales(self) -> int:
        """Clean sales_raw → fact_sales. Returns rows upserted."""
        logger.info("Cleaning sales_raw → fact_sales …")
        rows = DatabaseConnector.execute(
            "SELECT vin, customer_id, model, invoice_date, price, created_at FROM sales_raw",
            fetch=True,
        )

        df = pd.DataFrame(rows)
        if df.empty:
            logger.warning("No rows found in sales_raw.")
            return 0

        # Parse price
        df["price_num"] = df["price"].apply(parse_indonesian_price)
        df["price_class"] = df["price_num"].apply(classify_price)

        # Detect potential duplicates: same customer_id + model + invoice_date
        dup_mask = df.duplicated(subset=["customer_id", "model", "invoice_date"], keep="first")
        df["is_duplicate"] = dup_mask.astype(int)

        dup_count = dup_mask.sum()
        if dup_count:
            logger.warning(
                "Detected %d potential duplicate sale(s) – flagged with is_duplicate=1.",
                dup_count,
            )

        records = []
        for _, r in df.iterrows():
            if r["price_num"] is None:
                logger.warning("Skipping VIN %s: could not parse price %r.", r["vin"], r["price"])
                continue
            records.append({
                "vin":          r["vin"],
                "customer_id":  int(r["customer_id"]),
                "model":        r["model"],
                "invoice_date": r["invoice_date"],
                "price":        r["price_num"],
                "price_class":  r["price_class"],
                "is_duplicate": int(r["is_duplicate"]),
                "created_at":   r["created_at"],
            })

        with DatabaseConnector.get_engine().begin() as conn:
            conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
            conn.execute(text("TRUNCATE TABLE fact_sales"))
            conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
            conn.execute(
                text(
                    """
                    INSERT INTO fact_sales
                        (vin, customer_id, model, invoice_date,
                         price, price_class, is_duplicate, created_at)
                    VALUES
                        (:vin, :customer_id, :model, :invoice_date,
                         :price, :price_class, :is_duplicate, :created_at)
                    """
                ),
                records,
            )

        logger.info("fact_sales: %d rows loaded.", len(records))
        return len(records)

    def clean_after_sales(self) -> int:
        """Clean after_sales_raw → fact_after_sales. Returns rows upserted."""
        logger.info("Cleaning after_sales_raw → fact_after_sales …")

        after_rows = DatabaseConnector.execute(
            """
            SELECT service_ticket, vin, customer_id, model,
                   service_date, service_type, created_at
            FROM   after_sales_raw
            """,
            fetch=True,
        )

        # Build a set of known VINs from fact_sales for validation
        known_vins_rows = DatabaseConnector.execute(
            "SELECT vin FROM fact_sales", fetch=True
        )
        known_vins = {r["vin"] for r in known_vins_rows}

        records = []
        orphan_count = 0
        for row in after_rows:
            vin_exists = 1 if row["vin"] in known_vins else 0
            if not vin_exists:
                orphan_count += 1
                logger.warning(
                    "Orphan VIN %r in ticket %r – not found in fact_sales.",
                    row["vin"], row["service_ticket"],
                )
            records.append({
                "service_ticket": row["service_ticket"],
                "vin":            row["vin"],
                "customer_id":    int(row["customer_id"]),
                "model":          row["model"],
                "service_date":   row["service_date"],
                "service_type":   row["service_type"],
                "vin_exists":     vin_exists,
                "created_at":     row["created_at"],
            })

        if not records:
            logger.warning("No rows found in after_sales_raw.")
            return 0

        with DatabaseConnector.get_engine().begin() as conn:
            conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
            conn.execute(text("TRUNCATE TABLE fact_after_sales"))
            conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
            conn.execute(
                text(
                    """
                    INSERT INTO fact_after_sales
                        (service_ticket, vin, customer_id, model,
                         service_date, service_type, vin_exists, created_at)
                    VALUES
                        (:service_ticket, :vin, :customer_id, :model,
                         :service_date, :service_type, :vin_exists, :created_at)
                    """
                ),
                records,
            )

        logger.info(
            "fact_after_sales: %d rows loaded (%d orphan VINs flagged).",
            len(records), orphan_count,
        )
        return len(records)

    def clean_all(self) -> dict:
        """Run all cleaning steps. Returns a summary dict."""
        return {
            "dim_customers":    self.clean_customers(),
            "dim_addresses":    self.clean_addresses(),
            "fact_sales":       self.clean_sales(),
            "fact_after_sales": self.clean_after_sales(),
        }

import os
from datetime import datetime
from typing import List

import pandas as pd
from tabulate import tabulate

from app.utils.logger import get_logger

logger = get_logger(__name__)

_OUTPUT_DIR = "./output"


def _ensure_output_dir() -> None:
    os.makedirs(_OUTPUT_DIR, exist_ok=True)


def _format_rupiah(value) -> str:
    """Format a numeric value as Indonesian Rupiah string."""
    try:
        v = float(value)
        return f"Rp {v:,.0f}".replace(",", ".")
    except (TypeError, ValueError):
        return str(value)


# ─────────────────────────────────────────────────────────────────────────────
# Report 1 – Sales Performance
# ─────────────────────────────────────────────────────────────────────────────

def render_sales_performance(rows: List[dict], export_csv: bool = True) -> None:
    """
    Print dm_sales_performance to console and optionally save as CSV.

    Expected row keys: periode, class, model, total, record_count
    """
    if not rows:
        print("\n[Report 1] dm_sales_performance – no data found.\n")
        return

    df = pd.DataFrame(rows)
    df.rename(columns={"class_": "class"}, inplace=True)

    display_df = df.copy()
    display_df["total"] = display_df["total"].apply(_format_rupiah)

    print("\n" + "=" * 70)
    print("  REPORT 1 – SALES PERFORMANCE (per Periode / Class / Model)")
    print("=" * 70)
    print(tabulate(display_df, headers="keys", tablefmt="pretty", showindex=False))
    print(f"  Total records: {len(df)}")
    print("=" * 70 + "\n")

    if export_csv:
        _ensure_output_dir()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(_OUTPUT_DIR, f"report_sales_performance_{timestamp}.csv")
        df.to_csv(path, index=False)
        logger.info("Report 1 exported to: %s", path)


# ─────────────────────────────────────────────────────────────────────────────
# Report 2 – After-Sales Priority
# ─────────────────────────────────────────────────────────────────────────────

def render_after_sales_priority(rows: List[dict], export_csv: bool = True) -> None:
    """
    Print dm_after_sales_priority to console and optionally save as CSV.

    Expected row keys: periode, vin, customer_name, address, count_service, priority
    """
    if not rows:
        print("\n[Report 2] dm_after_sales_priority – no data found.\n")
        return

    df = pd.DataFrame(rows)

    display_df = df.copy()
    display_df["address"] = display_df["address"].apply(
        lambda x: (str(x)[:40] + "…") if len(str(x)) > 43 else str(x)
    )

    print("\n" + "=" * 80)
    print("  REPORT 2 – AFTER-SALES CUSTOMER PRIORITY (per Tahun / VIN)")
    print("=" * 80)
    print(tabulate(display_df, headers="keys", tablefmt="pretty", showindex=False))
    print(f"  Total records: {len(df)}")
    print("=" * 80 + "\n")

    if export_csv:
        _ensure_output_dir()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(_OUTPUT_DIR, f"report_after_sales_priority_{timestamp}.csv")
        df.to_csv(path, index=False)
        logger.info("Report 2 exported to: %s", path)


# ─────────────────────────────────────────────────────────────────────────────
# Pipeline summary banner
# ─────────────────────────────────────────────────────────────────────────────

def render_pipeline_summary(summary: dict, title: str = "Pipeline Summary") -> None:
    """Print a key-value summary dict in a bordered box."""
    print("\n" + "─" * 50)
    print(f"  {title}")
    print("─" * 50)
    for key, value in summary.items():
        print(f"  {key:<30} {value}")
    print("─" * 50 + "\n")

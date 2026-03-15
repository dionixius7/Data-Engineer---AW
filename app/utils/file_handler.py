import os
import re
from datetime import date, datetime
from typing import List, Optional, Tuple

from app.config.settings import app_config
from app.utils.logger import get_logger

logger = get_logger(__name__)

_FILE_REGEX = re.compile(r"customer_addresses_(\d{8})\.csv$", re.IGNORECASE)


def list_csv_files(folder: Optional[str] = None) -> List[Tuple[str, date]]:

    folder = folder or app_config.csv_folder
    if not os.path.isdir(folder):
        logger.warning("CSV folder does not exist: %s", folder)
        return []

    results: List[Tuple[str, date]] = []
    for filename in os.listdir(folder):
        match = _FILE_REGEX.match(filename)
        if match:
            file_date = datetime.strptime(match.group(1), "%Y%m%d").date()
            full_path = os.path.join(folder, filename)
            results.append((full_path, file_date))
            logger.debug("Found CSV file: %s (date=%s)", filename, file_date)

    results.sort(key=lambda x: x[1])
    return results


def extract_date_from_filename(filepath: str) -> Optional[date]:
    """Return the date embedded in a CSV filename, or None if not matching."""
    filename = os.path.basename(filepath)
    match = _FILE_REGEX.match(filename)
    if match:
        return datetime.strptime(match.group(1), "%Y%m%d").date()
    return None


def today_csv_path(folder: Optional[str] = None) -> Optional[str]:
    """Return the full path for today's CSV file if it exists, else None."""
    folder = folder or app_config.csv_folder
    today_str = date.today().strftime("%Y%m%d")
    filename  = f"customer_addresses_{today_str}.csv"
    full_path = os.path.join(folder, filename)
    return full_path if os.path.isfile(full_path) else None

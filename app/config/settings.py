"""
app/config/settings.py
======================
Centralised application configuration.
All values are read from environment variables (with sensible defaults)
so the same code runs both locally and inside Docker containers.
"""

import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()


@dataclass
class DatabaseConfig:
    host: str     = field(default_factory=lambda: os.getenv("DB_HOST", "localhost"))
    port: int     = field(default_factory=lambda: int(os.getenv("DB_PORT", "3307")))
    user: str     = field(default_factory=lambda: os.getenv("DB_USER", "root"))
    password: str = field(default_factory=lambda: os.getenv("DB_PASSWORD", ""))
    database: str = field(default_factory=lambda: os.getenv("DB_NAME", "maju_jaya_dw"))
    pool_size: int = 5
    pool_recycle: int = 3600  # seconds

    @property
    def url(self) -> str:
        return (
            f"mysql+mysqlconnector://{self.user}:{self.password}"
            f"@{self.host}:{self.port}/{self.database}"
            f"?charset=utf8mb4"
        )


@dataclass
class AppConfig:
    csv_folder: str = field(default_factory=lambda: os.getenv("CSV_FOLDER", "./data/csv"))
    log_level: str  = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))
    log_file: str   = field(default_factory=lambda: os.getenv("LOG_FILE", "./logs/app.log"))
    # Scheduler — controlled via SCHEDULE_TYPE and SCHEDULE_VALUE in .env
    # SCHEDULE_TYPE : "daily_at" | "every_minutes" | "every_hours"
    # SCHEDULE_VALUE: "08:00"   |  "10"            |  "1"
    schedule_type: str  = field(default_factory=lambda: os.getenv("SCHEDULE_TYPE", "daily_at"))
    schedule_value: str = field(default_factory=lambda: os.getenv("SCHEDULE_VALUE", "08:00"))
    # Pattern for daily CSV files: customer_addresses_YYYYMMDD.csv
    csv_pattern: str = "customer_addresses_{date}.csv"
    csv_date_format: str = "%Y%m%d"


# Module-level singletons – import these everywhere
db_config  = DatabaseConfig()
app_config = AppConfig()

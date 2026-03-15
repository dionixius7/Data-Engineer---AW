# Maju Jaya — End-to-End ETL Pipeline & Data Warehouse
## Arsitektur Proyek

```
Source Systems
    │
    ├── MySQL (customers_raw, sales_raw, after_sales_raw)
    └── File Share (customer_addresses_YYYYMMDD.csv — harian)
    │
    ▼  [Task 1: Datalanding]
┌─────────────────────────────────────────┐
│  L1 — RAW (Landing Zone)                │
│  customers_raw  |  sales_raw            │
│  after_sales_raw  |  customer_addresses_raw │
│  etl_pipeline_log                       │
└─────────────────────────────────────────┘
    │
    ▼  [Task 2a: Cleaning Python/SQL]
┌─────────────────────────────────────────┐
│  L2 — STAGING (Cleaned & Standardised) │
│  dim_customers  |  dim_addresses        │
│  fact_sales     |  fact_after_sales     │
└─────────────────────────────────────────┘
    │
    ▼  [Task 2b: Datamart Build]
┌─────────────────────────────────────────┐
│  L3 — DATAMART (Analyst-Ready)         │
│  dm_sales_performance                   │
│  dm_after_sales_priority                │
└─────────────────────────────────────────┘
```

---

## Struktur Kode (MVC)

```
├── main.py                        ← CLI entry point
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
│
├── app/
│   ├── config/
│   │   └── settings.py            ← Konfigurasi (env vars)
│   │
│   ├── models/                    ← M – MODEL (SQLAlchemy ORM)
│   │   ├── base.py
│   │   ├── raw/                   ← L1 raw table models
│   │   ├── staging/               ← L2 staging table models
│   │   └── datamart/              ← L3 datamart table models
│   │
│   ├── controllers/               ← C – CONTROLLER (orchestration)
│   │   ├── datalanding_controller.py   ← Task 1
│   │   ├── cleaning_controller.py      ← Task 2a
│   │   └── report_controller.py        ← Task 2b
│   │
│   ├── views/                     ← V – VIEW (output formatting)
│   │   └── report_view.py
│   │
│   ├── services/                  ← Business logic layer
│   │   ├── csv_ingestion_service.py
│   │   ├── data_cleaning_service.py
│   │   └── datamart_service.py
│   │
│   └── utils/
│       ├── db_connector.py
│       ├── logger.py
│       └── file_handler.py
│
├── sql/
│   ├── ddl/                       ← CREATE TABLE statements (4 files per layer)
│   ├── dml/                       ← Seed data
│   └── reports/                   ← Report queries (Task 2b)
│
├── data/csv/                      ← Daily CSV files
├── diagrams/                      ← DWH design (draw.io)
└── output/                        ← Generated CSV reports
```

## Cara Menjalankan Proyek

### Prasyarat

- Docker & Docker Compose (untuk Docker mode)
- Python 3.11+ (untuk local mode)
- MySQL 8.0+ (untuk local mode)

---

### Docker 

```bash
# 1. Clone / masuk ke direktori proyek
cd DE-AW

# 2. Salin environment file
cp .env.example .env

# 3. Jalankan seluruh stack
docker-compose up -d

# 4. Tunggu MySQL sehat (~30 detik), lalu jalankan seed data
docker exec -i maju_jaya_mysql mysql -u dwuser -pdwpassword maju_jaya_dw \
  < sql/dml/seed_data.sql

# 5. Jalankan full ETL pipeline
docker exec maju_jaya_app python main.py --task all

```
---

### Option B — Local Python

```bash
# 1. Buat virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# 2. Install dependencies
pip install -r requirements.txt

# 3. Salin dan isi .env
cp .env.example .env
# Edit .env sesuai kredensial MySQL lokal Anda

# 4. Inisialisasi database (jalankan DDL)
mysql -u root -p < sql/ddl/01_create_database.sql
mysql -u root -p maju_jaya_dw < sql/ddl/02_create_raw_tables.sql
mysql -u root -p maju_jaya_dw < sql/ddl/03_create_staging_tables.sql
mysql -u root -p maju_jaya_dw < sql/ddl/04_create_datamart_tables.sql

# 5. Muat seed data
mysql -u dwuser -p maju_jaya_dw < sql/dml/seed_data.sql

# 6. Salin CSV contoh ke data/csv/
# (sudah ada: data/csv/customer_addresses_20260314.csv)

# 7. Jalankan pipeline
python main.py --task all

# 8. Lihat output
ls output/
```

---

## Struktur Direktori Lengkap

```
DE-AW/
├── .env.example
├── .gitignore
├── docker-compose.yml
├── Dockerfile
├── main.py
├── requirements.txt
│
├── app/
│   ├── __init__.py
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py
│   ├── controllers/
│   │   ├── __init__.py
│   │   ├── cleaning_controller.py
│   │   ├── datalanding_controller.py
│   │   └── report_controller.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── datamart/
│   │   │   ├── __init__.py
│   │   │   ├── dm_after_sales_priority.py
│   │   │   └── dm_sales_performance.py
│   │   ├── raw/
│   │   │   ├── __init__.py
│   │   │   ├── after_sales_raw.py
│   │   │   ├── customer_addresses_raw.py
│   │   │   ├── customers_raw.py
│   │   │   ├── etl_pipeline_log.py
│   │   │   └── sales_raw.py
│   │   └── staging/
│   │       ├── __init__.py
│   │       ├── dim_addresses.py
│   │       ├── dim_customers.py
│   │       ├── fact_after_sales.py
│   │       └── fact_sales.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── csv_ingestion_service.py
│   │   ├── data_cleaning_service.py
│   │   └── datamart_service.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── db_connector.py
│   │   ├── file_handler.py
│   │   └── logger.py
│   └── views/
│       ├── __init__.py
│       └── report_view.py
│
├── data/
│   └── csv/
│       └── customer_addresses_20260314.csv
│
├── diagrams/
│   └── datawarehouse_design.drawio
│
├── output/               ← Generated report CSVs (dibuat saat runtime)
│
├── logs/                 ← Rotating log files (dibuat saat runtime)
│
└── sql/
    ├── ddl/
    │   ├── 01_create_database.sql
    │   ├── 02_create_raw_tables.sql
    │   ├── 03_create_staging_tables.sql
    │   └── 04_create_datamart_tables.sql
    ├── dml/
    │   └── seed_data.sql
    └── reports/
        ├── report_after_sales_priority.sql
        └── report_sales_performance.sql
```

---


## .env Example
```
# Database Configuration
DB_HOST=
DB_PORT=
DB_USER=
DB_PASSWORD=
DB_NAME=

# MySQL Root Password (used by Docker)
MYSQL_ROOT_PASSWORD=

# Application Configuration
CSV_FOLDER=./data/csv
LOG_LEVEL=INFO
LOG_FILE=./logs/app.log


## Scheduler Configuration
## Jalankan setiap hari jam 07:00
SCHEDULE_TYPE=daily_at
SCHEDULE_VALUE=07:00

## Atau setiap 10 menit
# SCHEDULE_TYPE=every_minutes
# SCHEDULE_VALUE=10

## Atau setiap 1 jam
# SCHEDULE_TYPE=every_hours
# SCHEDULE_VALUE=1
```

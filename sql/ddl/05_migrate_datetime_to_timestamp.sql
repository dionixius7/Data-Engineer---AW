-- ============================================================
-- PURPOSE: Migrate all DATETIME columns to TIMESTAMP across
--          all layers (Raw, Staging, Datamart).
-- ============================================================

USE maju_jaya_dw;

-- ----------------------------------------------------------
-- L1 RAW LAYER
-- ----------------------------------------------------------

ALTER TABLE customers_raw
    MODIFY COLUMN created_at TIMESTAMP NULL;

ALTER TABLE sales_raw
    MODIFY COLUMN created_at TIMESTAMP NULL;

ALTER TABLE after_sales_raw
    MODIFY COLUMN created_at TIMESTAMP NULL;

ALTER TABLE customer_addresses_raw
    MODIFY COLUMN created_at TIMESTAMP NULL,
    MODIFY COLUMN loaded_at  TIMESTAMP NULL;

ALTER TABLE etl_pipeline_log
    MODIFY COLUMN started_at   TIMESTAMP NOT NULL,
    MODIFY COLUMN completed_at TIMESTAMP NULL;

-- ----------------------------------------------------------
-- L2 STAGING LAYER
-- ----------------------------------------------------------

ALTER TABLE dim_customers
    MODIFY COLUMN created_at TIMESTAMP NULL,
    MODIFY COLUMN updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP;

ALTER TABLE dim_addresses
    MODIFY COLUMN created_at TIMESTAMP NULL,
    MODIFY COLUMN updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP;

ALTER TABLE fact_sales
    MODIFY COLUMN created_at TIMESTAMP NULL,
    MODIFY COLUMN updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP;

ALTER TABLE fact_after_sales
    MODIFY COLUMN created_at TIMESTAMP NULL,
    MODIFY COLUMN updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP;

-- ----------------------------------------------------------
-- L3 DATAMART LAYER
-- ----------------------------------------------------------

ALTER TABLE dm_sales_performance
    MODIFY COLUMN updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP;

ALTER TABLE dm_after_sales_priority
    MODIFY COLUMN updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP;

-- ============================================================
-- LAYER: L3 – Datamart
-- PURPOSE: Pre-aggregated, analyst-ready tables for reporting.
--          Rebuilt fully on each daily job run.
-- ============================================================

USE maju_jaya_dw;

-- ----------------------------------------------------------
-- dm_sales_performance
-- Report: total nominal penjualan per periode / class / model
-- Periode format: YYYY-MM
-- Class: LOW (100–250 jt), MEDIUM (250–400 jt), HIGH (>400 jt)
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS dm_sales_performance (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    periode         VARCHAR(7)    NOT NULL,       -- YYYY-MM
    class           VARCHAR(15)   NOT NULL,       -- LOW | MEDIUM | HIGH
    model           VARCHAR(100)  NOT NULL,
    total           DECIMAL(20,2) NOT NULL,       -- sum of price in this bucket
    record_count    INT           NOT NULL DEFAULT 0,
    updated_at      TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP
                                  ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_sales_perf (periode, class, model)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------
-- dm_after_sales_priority
-- Report: service count per year per VIN + customer priority
-- Periode format: YYYY
-- Priority: HIGH (>10 servis), MED (5–10), LOW (<5)
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS dm_after_sales_priority (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    periode         VARCHAR(4)    NOT NULL,       -- YYYY
    vin             VARCHAR(50)   NOT NULL,
    customer_name   VARCHAR(255),
    address         TEXT,
    count_service   INT           NOT NULL DEFAULT 0,
    priority        VARCHAR(5)    NOT NULL,       -- HIGH | MED | LOW
    updated_at      TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP
                                  ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_as_priority (periode, vin)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- LAYER: L2 – Staging / Cleaned & Standardized
-- PURPOSE: Cleansed, type-corrected, validated data.
--          Serves as the single source of truth for datamarts.
-- ============================================================

USE maju_jaya_dw;

-- ----------------------------------------------------------
-- dim_customers: cleaned customer master data
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS dim_customers (
    customer_id     INT           PRIMARY KEY,
    name            VARCHAR(255)  NOT NULL,
    dob             DATE,                        -- NULL when unparseable or intentionally empty
    customer_type   ENUM('INDIVIDUAL','CORPORATE','UNKNOWN') NOT NULL DEFAULT 'UNKNOWN',
    dob_flag        VARCHAR(20)   NOT NULL DEFAULT 'NULL',
                                                 -- VALID | SUSPECT_OLD | SUSPECT_FUTURE
                                                 -- INVALID_FORMAT | NULL
    created_at      TIMESTAMP,
    updated_at      TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP
                                  ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------
-- dim_addresses: cleaned address dimension
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS dim_addresses (
    id              INT           PRIMARY KEY,
    customer_id     INT           NOT NULL,
    address         VARCHAR(500),
    city            VARCHAR(100),
    province        VARCHAR(100),
    created_at      TIMESTAMP,
    updated_at      TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP
                                  ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_dim_addr_customer FOREIGN KEY (customer_id)
        REFERENCES dim_customers(customer_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------
-- fact_sales: cleaned transaction facts
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS fact_sales (
    vin             VARCHAR(50)   PRIMARY KEY,
    customer_id     INT           NOT NULL,
    model           VARCHAR(100)  NOT NULL,
    invoice_date    DATE          NOT NULL,
    price           DECIMAL(18,2) NOT NULL,
    price_class     ENUM('LOW','MEDIUM','HIGH','OUT_OF_RANGE') NOT NULL,
    is_duplicate    TINYINT(1)    NOT NULL DEFAULT 0,
    created_at      TIMESTAMP,
    updated_at      TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP
                                  ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_fact_sales_customer FOREIGN KEY (customer_id)
        REFERENCES dim_customers(customer_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------
-- fact_after_sales: cleaned after-sales service records
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS fact_after_sales (
    service_ticket  VARCHAR(50)   PRIMARY KEY,
    vin             VARCHAR(50)   NOT NULL,
    customer_id     INT           NOT NULL,
    model           VARCHAR(100)  NOT NULL,
    service_date    DATE          NOT NULL,
    service_type    VARCHAR(20)   NOT NULL,
    vin_exists      TINYINT(1)    NOT NULL DEFAULT 1,  -- 0 = VIN not found in fact_sales
    created_at      TIMESTAMP,
    updated_at      TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP
                                  ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_fact_as_customer FOREIGN KEY (customer_id)
        REFERENCES dim_customers(customer_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

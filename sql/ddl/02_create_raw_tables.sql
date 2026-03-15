USE maju_jaya_dw;

-- ----------------------------------------------------------
-- customers_raw: loaded from existing MySQL source
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS customers_raw (
    id          INT,
    name        VARCHAR(255),
    dob         VARCHAR(50),          
    created_at  TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------
-- sales_raw: loaded from existing MySQL source
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS sales_raw (
    vin          VARCHAR(50),
    customer_id  INT,
    model        VARCHAR(100),
    invoice_date DATE,
    price        VARCHAR(50),         
    created_at   TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------
-- after_sales_raw: loaded from existing MySQL source
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS after_sales_raw (
    service_ticket  VARCHAR(50),
    vin             VARCHAR(50),
    customer_id     INT,
    model           VARCHAR(100),
    service_date    DATE,
    service_type    VARCHAR(20),      
    created_at      TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------
-- customer_addresses_raw: loaded daily from CSV files
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS customer_addresses_raw (
    id            INT,
    customer_id   INT,
    address       VARCHAR(500),
    city          VARCHAR(100),
    province      VARCHAR(100),
    created_at    TIMESTAMP,
    source_file   VARCHAR(255),        
    loaded_at     TIMESTAMP            
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------
-- etl_pipeline_log: audit trail for all ETL executions
-- ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS etl_pipeline_log (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    pipeline_name       VARCHAR(100)  NOT NULL,
    source_file         VARCHAR(255),
    status              ENUM('STARTED', 'SUCCESS', 'FAILED') NOT NULL,
    records_processed   INT           DEFAULT 0,
    error_message       TEXT,
    started_at          TIMESTAMP     NOT NULL,
    completed_at        TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

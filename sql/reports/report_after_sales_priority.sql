-- ============================================================
-- FILE: report_after_sales_priority.sql
-- TASK: 2b – Report 2
-- PURPOSE: Rekap jumlah servis per tahun (YYYY) per VIN,
--          lengkap dengan nama customer, alamat, dan priority.
--
-- Priority:
--   HIGH : > 10 kali servis
--   MED  :   5 – 10 kali servis
--   LOW  : < 5 kali servis
--
-- Asumsi: job berjalan harian → fact_after_sales sudah bersih.
--         Alamat diambil dari dim_addresses (latest per customer).
-- ============================================================

USE maju_jaya_dw;

-- ─── Version A: query dari staging (recommended) ────────────
SELECT
    DATE_FORMAT(fas.service_date, '%Y')  AS periode,
    fas.vin,
    dc.name                              AS customer_name,
    COALESCE(
        CONCAT_WS(', ', da.address, da.city, da.province),
        'Alamat tidak tersedia'
    )                                    AS address,
    COUNT(fas.service_ticket)            AS count_service,
    CASE
        WHEN COUNT(fas.service_ticket) > 10               THEN 'HIGH'
        WHEN COUNT(fas.service_ticket) BETWEEN 5 AND 10   THEN 'MED'
        ELSE                                                   'LOW'
    END                                  AS priority
FROM fact_after_sales fas
LEFT JOIN dim_customers  dc  ON fas.customer_id = dc.customer_id
LEFT JOIN (
    -- latest address per customer
    SELECT  customer_id, address, city, province
    FROM (
        SELECT  customer_id, address, city, province,
                ROW_NUMBER() OVER (
                    PARTITION BY customer_id
                    ORDER BY     created_at DESC
                ) AS rn
        FROM dim_addresses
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
    count_service DESC,
    fas.vin       ASC;


-- ─── Version B: query dari raw (tanpa staging, untuk referensi) ───
SELECT
    DATE_FORMAT(ar.service_date, '%Y')  AS periode,
    ar.vin,
    cr.name                             AS customer_name,
    COALESCE(
        CONCAT_WS(', ', latest_addr.address, latest_addr.city, latest_addr.province),
        'Alamat tidak tersedia'
    )                                   AS address,
    COUNT(ar.service_ticket)            AS count_service,
    CASE
        WHEN COUNT(ar.service_ticket) > 10              THEN 'HIGH'
        WHEN COUNT(ar.service_ticket) BETWEEN 5 AND 10  THEN 'MED'
        ELSE                                                 'LOW'
    END                                 AS priority
FROM after_sales_raw ar
LEFT JOIN customers_raw cr ON ar.customer_id = cr.id
LEFT JOIN (
    SELECT  customer_id, address, city, province
    FROM (
        SELECT  customer_id, address, city, province,
                ROW_NUMBER() OVER (
                    PARTITION BY customer_id
                    ORDER BY     created_at DESC
                ) AS rn
        FROM customer_addresses_raw
    ) ranked
    WHERE rn = 1
) latest_addr ON ar.customer_id = latest_addr.customer_id
GROUP BY
    DATE_FORMAT(ar.service_date, '%Y'),
    ar.vin,
    cr.name,
    latest_addr.address,
    latest_addr.city,
    latest_addr.province
ORDER BY
    periode       ASC,
    count_service DESC,
    ar.vin        ASC;

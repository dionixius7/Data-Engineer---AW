-- ============================================================
-- FILE: report_sales_performance.sql
-- TASK: 2b – Report 1
-- PURPOSE: Rekap nominal penjualan per periode (YYYY-MM),
--          class harga, dan model kendaraan.
--
-- Klasifikasi harga:
--   LOW    : 100.000.000 – 250.000.000
--   MEDIUM : 250.000.001 – 400.000.000
--   HIGH   : > 400.000.000
--
-- Asumsi: job berjalan harian → data di fact_sales sudah bersih.
--         Query ini dibuat dari staging layer (fact_sales).
-- ============================================================

USE maju_jaya_dw;

-- ─── Version A: query langsung dari staging (recommended) ───
SELECT
    DATE_FORMAT(fs.invoice_date, '%Y-%m') AS periode,
    fs.price_class                        AS class,
    fs.model,
    SUM(fs.price)                         AS total
FROM fact_sales fs
WHERE fs.is_duplicate = 0          -- exclude duplicate transactions
GROUP BY
    DATE_FORMAT(fs.invoice_date, '%Y-%m'),
    fs.price_class,
    fs.model
ORDER BY
    periode ASC,
    class   ASC,
    model   ASC;


-- ─── Version B: query dari raw (tanpa staging, untuk referensi) ───
SELECT
    DATE_FORMAT(sr.invoice_date, '%Y-%m') AS periode,
    CASE
        WHEN CAST(REPLACE(sr.price, '.', '') AS DECIMAL(18,2))
             BETWEEN 100000000 AND 250000000 THEN 'LOW'
        WHEN CAST(REPLACE(sr.price, '.', '') AS DECIMAL(18,2))
             BETWEEN 250000001 AND 400000000 THEN 'MEDIUM'
        WHEN CAST(REPLACE(sr.price, '.', '') AS DECIMAL(18,2))
             > 400000000                      THEN 'HIGH'
        ELSE 'OUT_OF_RANGE'
    END AS class,
    sr.model,
    SUM(CAST(REPLACE(sr.price, '.', '') AS DECIMAL(18,2))) AS total
FROM sales_raw sr
WHERE sr.price      IS NOT NULL
  AND sr.price      != ''
  AND sr.invoice_date IS NOT NULL
GROUP BY
    DATE_FORMAT(sr.invoice_date, '%Y-%m'),
    class,
    sr.model
ORDER BY
    periode ASC,
    class   ASC,
    model   ASC;

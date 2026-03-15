USE maju_jaya_dw;

-- ------------------------------------------------------------
-- customers_raw  (original 6 rows + 6 dummy rows)
-- Intentional data quality issues kept for cleaning demo
-- ------------------------------------------------------------
INSERT INTO customers_raw (id, name, dob, created_at) VALUES
-- Original rows (as provided in the test)
(1,  'Antonio',       '1998-08-04',  '2025-03-01 14:24:40'),
(2,  'Brandon',       '2001-04-21',  '2025-03-02 08:12:54'),
(3,  'Charlie',       '1980/11/15',  '2025-03-02 11:20:02'),   -- slash separator
(4,  'Dominikus',     '14/01/1995',  '2025-03-03 09:50:41'),   -- DD/MM/YYYY
(5,  'Erik',          '1900-01-01',  '2025-03-03 17:22:03'),   -- suspect year
(6,  'PT Black Bird', NULL,          '2025-03-04 12:52:16'),   -- corporate, no DOB
-- Dummy rows
(7,  'Farida Hanum',       '1990-05-15',  '2025-03-05 10:30:00'),
(8,  'Grace Santos',       '1985-12-03',  '2025-03-05 11:15:00'),
(9,  'CV Horizon Motors',  NULL,          '2025-03-06 09:00:00'),  -- corporate
(10, 'Henry Tan',          '1992-07-28',  '2025-03-06 14:22:00'),
(11, 'Irena Kusuma',       '1988/03/17',  '2025-03-07 08:45:00'),  -- slash separator
(12, 'Joko Widiatmoko',    '25/06/1975',  '2025-03-07 16:00:00');  -- DD/MM/YYYY

-- ------------------------------------------------------------
-- sales_raw  (original 5 rows + 7 dummy rows)
-- price uses Indonesian dot notation stored as VARCHAR
-- ------------------------------------------------------------
INSERT INTO sales_raw (vin, customer_id, model, invoice_date, price, created_at) VALUES
-- Original rows
('JIS8135SAD', 1, 'RAIZA',  '2025-03-01', '350.000.000', '2025-03-01 14:24:40'),
('MAS8160POE', 3, 'RANGGO', '2025-05-19', '430.000.000', '2025-05-19 14:29:21'),
('JLK1368KDE', 4, 'INNAVO', '2025-05-22', '600.000.000', '2025-05-22 16:10:28'),
('JLK1869KDF', 6, 'VELOS',  '2025-08-02', '390.000.000', '2025-08-02 14:04:31'),
('JLK1962KOP', 6, 'VELOS',  '2025-08-02', '390.000.000', '2025-08-02 15:21:04'),  -- potential dup
-- Dummy rows (varied price classes across different months)
('KON1234ABC', 7,  'NEXUS',  '2025-04-15', '175.000.000', '2025-04-15 10:30:00'),  -- LOW
('POI5678DEF', 8,  'RAIZA',  '2025-04-20', '280.000.000', '2025-04-20 11:15:00'),  -- MEDIUM
('GHJ9012GHI', 10, 'INNAVO', '2025-06-15', '620.000.000', '2025-06-15 09:00:00'),  -- HIGH
('LMN3456JKL', 11, 'VELOS',  '2025-07-01', '390.000.000', '2025-07-01 14:00:00'),  -- MEDIUM
('QRS7890MNO', 12, 'NEXUS',  '2025-08-15', '150.000.000', '2025-08-15 16:30:00'),  -- LOW
('TUV2345PQR', 2,  'RANGGO', '2025-09-10', '210.000.000', '2025-09-10 09:45:00'),  -- LOW
('WXY6789STU', 7,  'RAIZA',  '2025-10-05', '350.000.000', '2025-10-05 13:00:00');  -- MEDIUM

-- ------------------------------------------------------------
-- after_sales_raw  (original 3 rows + 20 dummy rows)
-- Added enough rows to demonstrate HIGH / MED / LOW priority
-- ------------------------------------------------------------
INSERT INTO after_sales_raw (service_ticket, vin, customer_id, model, service_date, service_type, created_at) VALUES
-- Original rows
('T124-kgu1', 'MAS8160POE', 3, 'RANGGO', '2025-07-11', 'BP', '2025-07-11 09:24:40'),
('T560-jga1', 'JLK1368KDE', 4, 'INNAVO', '2025-08-04', 'PM', '2025-08-04 10:12:54'),
('T521-oai8', 'POI1059IIK', 5, 'RAIZA',  '2026-09-10', 'GR', '2026-09-10 12:45:02'),  -- orphan VIN

-- GHJ9012GHI (customer 10, INNAVO, HIGH: 12 services in 2025)
('T001-hi01', 'GHJ9012GHI', 10, 'INNAVO', '2025-07-01', 'PM', '2025-07-01 10:00:00'),
('T001-hi02', 'GHJ9012GHI', 10, 'INNAVO', '2025-07-15', 'BP', '2025-07-15 11:00:00'),
('T001-hi03', 'GHJ9012GHI', 10, 'INNAVO', '2025-08-02', 'GR', '2025-08-02 09:00:00'),
('T001-hi04', 'GHJ9012GHI', 10, 'INNAVO', '2025-08-20', 'PM', '2025-08-20 10:30:00'),
('T001-hi05', 'GHJ9012GHI', 10, 'INNAVO', '2025-09-05', 'PM', '2025-09-05 08:45:00'),
('T001-hi06', 'GHJ9012GHI', 10, 'INNAVO', '2025-09-22', 'BP', '2025-09-22 14:00:00'),
('T001-hi07', 'GHJ9012GHI', 10, 'INNAVO', '2025-10-08', 'GR', '2025-10-08 11:00:00'),
('T001-hi08', 'GHJ9012GHI', 10, 'INNAVO', '2025-10-25', 'PM', '2025-10-25 09:00:00'),
('T001-hi09', 'GHJ9012GHI', 10, 'INNAVO', '2025-11-10', 'PM', '2025-11-10 10:00:00'),
('T001-hi10', 'GHJ9012GHI', 10, 'INNAVO', '2025-11-28', 'BP', '2025-11-28 13:00:00'),
('T001-hi11', 'GHJ9012GHI', 10, 'INNAVO', '2025-12-12', 'GR', '2025-12-12 09:30:00'),
('T001-hi12', 'GHJ9012GHI', 10, 'INNAVO', '2025-12-29', 'PM', '2025-12-29 11:00:00'),

-- POI5678DEF (customer 8, RAIZA, MED: 7 services in 2025)
('T002-me01', 'POI5678DEF', 8, 'RAIZA', '2025-06-01', 'PM', '2025-06-01 10:00:00'),
('T002-me02', 'POI5678DEF', 8, 'RAIZA', '2025-07-15', 'BP', '2025-07-15 11:00:00'),
('T002-me03', 'POI5678DEF', 8, 'RAIZA', '2025-08-01', 'PM', '2025-08-01 09:30:00'),
('T002-me04', 'POI5678DEF', 8, 'RAIZA', '2025-09-10', 'GR', '2025-09-10 14:00:00'),
('T002-me05', 'POI5678DEF', 8, 'RAIZA', '2025-10-05', 'PM', '2025-10-05 10:00:00'),
('T002-me06', 'POI5678DEF', 8, 'RAIZA', '2025-11-01', 'BP', '2025-11-01 11:30:00'),
('T002-me07', 'POI5678DEF', 8, 'RAIZA', '2025-12-15', 'PM', '2025-12-15 09:00:00'),

-- KON1234ABC (customer 7, NEXUS, LOW: 3 services in 2025)
('T003-lo01', 'KON1234ABC', 7, 'NEXUS', '2025-06-10', 'PM', '2025-06-10 10:00:00'),
('T003-lo02', 'KON1234ABC', 7, 'NEXUS', '2025-09-20', 'BP', '2025-09-20 11:00:00'),
('T003-lo03', 'KON1234ABC', 7, 'NEXUS', '2025-12-05', 'PM', '2025-12-05 09:00:00');

-- ------------------------------------------------------------
-- customer_addresses_raw  (from daily CSV ingestion)
-- ------------------------------------------------------------
INSERT INTO customer_addresses_raw (id, customer_id, address, city, province, created_at, source_file, loaded_at) VALUES
(1, 1,  'Jalan Mawar V, RT 1/RW 2',          'Bekasi',            'Jawa Barat',  '2026-03-01 14:24:40', 'customer_addresses_20260301.csv', NOW()),
(2, 3,  'Jl Ababil Indah',                   'Tangerang Selatan', 'Jawa Barat',  '2026-03-01 14:24:40', 'customer_addresses_20260301.csv', NOW()),
(3, 4,  'Jl. Kemang Raya 1 No 3',            'JAKARTA PUSAT',     'DKI JAKARTA', '2026-03-01 14:24:40', 'customer_addresses_20260301.csv', NOW()),
(4, 6,  'Astra Tower Jalan Yos Sudarso 12',  'Jakarta Utara',     'DKI Jakarta', '2026-03-01 14:24:40', 'customer_addresses_20260301.csv', NOW()),
(5, 7,  'Jl. Raya Bogor No. 88',             'Depok',             'Jawa Barat',  '2026-03-01 14:24:40', 'customer_addresses_20260301.csv', NOW()),
(6, 8,  'Perumahan Griya Asri Blok C No. 5', 'Surabaya',          'Jawa Timur',  '2026-03-01 14:24:40', 'customer_addresses_20260301.csv', NOW()),
(7, 9,  'Jl. Sudirman Kav 52-53',            'Jakarta Selatan',   'DKI Jakarta', '2026-03-01 14:24:40', 'customer_addresses_20260301.csv', NOW()),
(8, 10, 'Jl. Gatot Subroto No. 10',          'Bandung',           'Jawa Barat',  '2026-03-01 14:24:40', 'customer_addresses_20260301.csv', NOW()),
(9, 11, 'Komplek Permata Indah No. 14',      'Semarang',          'Jawa Tengah', '2026-03-01 14:24:40', 'customer_addresses_20260301.csv', NOW()),
(10,12, 'Jl. Ahmad Yani No. 25',             'Yogyakarta',        'DI Yogyakarta','2026-03-01 14:24:40','customer_addresses_20260301.csv', NOW());

CREATE DATABASE IF NOT EXISTS maju_jaya_dw
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE maju_jaya_dw;

GRANT ALL PRIVILEGES ON maju_jaya_dw.* TO 'dwuser'@'%';
FLUSH PRIVILEGES;

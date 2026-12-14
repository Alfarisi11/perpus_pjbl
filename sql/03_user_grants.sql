-- User aplikasi: least privilege (tanpa DROP, ALTER, GRANT OPTION)
CREATE USER IF NOT EXISTS 'app_web'@'localhost' IDENTIFIED BY 'perpuspuspus';
GRANT SELECT, INSERT, UPDATE, DELETE ON perpus.* TO 'app_web'@'localhost';
FLUSH PRIVILEGES;
-- Bukti untuk laporan:
SHOW GRANTS FOR 'app_web'@'localhost';

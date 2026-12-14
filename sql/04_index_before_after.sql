USE perpus;
-- LANGKAH 1 (SEBELUM): simpan hasil EXPLAIN ke laporan
EXPLAIN SELECT id, id_anggota, tgl_pinjam FROM peminjaman
WHERE tgl_pinjam BETWEEN '2026-01-01' AND '2026-01-31';
-- EXPLAIN ANALYZE SELECT ... (MySQL 8.0.18+) untuk waktu aktual

-- LANGKAH 2: pasang indeks
CREATE INDEX idx_pinjam_tgl ON peminjaman (tgl_pinjam);
CREATE INDEX idx_pinjam_anggota ON peminjaman (id_anggota);

-- LANGKAH 3 (SESUDAH): ulangi EXPLAIN yang sama, bandingkan type, key, rows
EXPLAIN SELECT id, id_anggota, tgl_pinjam FROM peminjaman
WHERE tgl_pinjam BETWEEN '2026-01-01' AND '2026-01-31';

-- Slow query log
SET GLOBAL slow_query_log = 'ON';
SET GLOBAL long_query_time = 1;

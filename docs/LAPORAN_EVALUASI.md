# Laporan Evaluasi — Aplikasi Perpustakaan Kampus (Kelompok ___)
Anggota: 1) ___ 2) ___ 3) ___ 4) ___

## 1. Rancangan basis data & integrasi (Anggota 1)
- Tempel ERD. Tabel: anggota, buku, peminjaman, denda, petugas, log_audit (FK: peminjaman→buku/anggota, denda→peminjaman).
- Koneksi: connection pool (size 5) lewat `.env`. Tempel `SHOW GRANTS`.
Basis data perpus dirancang untuk kasus perpustakaan kampus, terdiri dari enam tabel: anggota, buku, peminjaman, denda, petugas, dan log_audit. Relasi foreign key: peminjaman ke buku dan anggota, serta denda ke peminjaman (satu ke satu). Mesin penyimpanan InnoDB dipakai agar mendukung transaksi dan foreign key, dan charset utf8mb4 agar karakter khusus tampil benar. Aplikasi terhubung memakai user MySQL khusus app_web yang hanya memiliki hak SELECT, INSERT, UPDATE, dan DELETE pada database perpus (tanpa DROP, ALTER, maupun GRANT OPTION). Konfigurasi koneksi dibaca dari berkas .env yang tidak disimpan di Git, dan koneksi dikelola dengan connection pool berukuran 5 sehingga tidak membuka koneksi baru pada setiap permintaan.

## 2. Fungsionalitas API & transaksi (Anggota 2)
- Tabel endpoint (lihat `docs/openapi.yaml`). Tempel hasil `pytest -v`.
- Transaksi pinjam: stok−1 + insert peminjaman + audit. Bukti sukses dan rollback (STOK_HABIS).

## 3. Evaluasi keamanan (Anggota 3)
Kriteria → Bukti → Temuan → Risiko (Rendah/Sedang/Tinggi) → Perbaikan → Uji ulang
| Butir | Bukti | Temuan | Risiko | Perbaikan | Uji ulang |
|---|---|---|---|---|---|
| SQL injection (`' OR '1'='1`) | screenshot / pytest | ___ | ___ | query berparameter | ___ |
| Least privilege | SHOW GRANTS | ___ | ___ | tanpa DROP/ALTER | ___ |
| Hash kata sandi | cuplikan tabel petugas | ___ | ___ | bcrypt | ___ |
| Kredensial | cek repo | `.env` di .gitignore | ___ | ___ | ___ |
| TLS ke MySQL | ___ | (isi apa adanya, termasuk bila belum diterapkan) | ___ | ___ | ___ |
| Backup & uji restore | mysqldump + restore | ___ | ___ | ___ | ___ |
| Audit | isi `log_audit` | ___ | ___ | ___ | ___ |
Catatan UU PDP No. 27/2022: data pribadi anggota (nama, email, no. HP) dikumpulkan seperlunya.

## 4. Evaluasi interoperabilitas (Anggota 3)
JSON konsisten • format error seragam • utf8mb4 • tanggal ISO 8601 • versi `/api/v1` • OpenAPI • ekspor CSV/JSON (`mysql ... INTO OUTFILE` atau `mysqldump --tab`) • portabilitas SQL. Tempel contoh respons semua endpoint.

## 5. Evaluasi performa (Anggota 4) — angka HARUS hasil ukur sendiri
| Skenario | Sebelum | Perbaikan | Sesudah |
|---|---|---|---|
| GET /laporan/jumlah-pinjam (n1 vs JOIN) | ___ ms | JOIN | ___ ms |
| Query tgl_pinjam (EXPLAIN type, rows) | ALL, ___ | indeks idx_pinjam_tgl | range, ___ |
| 50 pengguna bersamaan | ___ ms; ___ % error | pool/indeks | ___ ms; ___ % error |

## 6. Rekomendasi & refleksi kelompok

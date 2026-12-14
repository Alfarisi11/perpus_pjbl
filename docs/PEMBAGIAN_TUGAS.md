# Pembagian Tugas PjBL (4 Anggota) — Kasus 1: Perpustakaan Kampus

Deadline SPADA: **Senin, 14 Desember 2026, 23:59**. Presentasi: 20 menit demo + 10 menit tanya jawab, slide maksimal 12.
Setiap anggota membuat **commit atas namanya sendiri** (rubrik: "riwayat commit teratur" dan "kontribusi merata").

| | Anggota 1 — Database & Integrasi | Anggota 2 — API & Transaksi | Anggota 3 — Keamanan & Interoperabilitas | Anggota 4 — Performa, Dokumentasi & Koordinator |
|---|---|---|---|---|
| Bobot rubrik utama | Rancangan DB & integrasi (20) | Fungsionalitas API & transaksi (15) | Keamanan (15) + Interoperabilitas (10) | Performa (15) + Dokumentasi/repo (10) |
| Berkas utama | `sql/01_schema.sql`, `02_seed.sql`, `03_user_grants.sql`, `db.py`, `.env.example` | `app.py` (CRUD buku, anggota, pinjam/kembali, denda) | `tests/test_evaluasi.py`, `docs/openapi.yaml`, `sql/buat_petugas.py` | `sql/04_index_before_after.sql`, `sql/seed_besar.py`, `bench/benchmark.py`, `README.md` |
| Tugas | Gambar ERD (5 tabel + log_audit); jalankan DDL; buat user `app_web` + `SHOW GRANTS`; pool & `.env`; tangkapan layar tabel | Jalankan & uji semua endpoint di Postman; uji transaksi sukses **dan** rollback (stok habis); cek kode status | Uji `' OR '1'='1` di semua parameter; bukti hash bcrypt di tabel `petugas`; uji karakter khusus (utf8mb4), tanggal ISO 8601; validasi OpenAPI | `seed_besar.py`; EXPLAIN sebelum/sesudah indeks; benchmark `mode=n1` vs JOIN; benchmark 50 pengguna; isi tabel sebelum/sesudah; kelola repo Git |
| Bukti untuk laporan | ERD, DDL, SHOW GRANTS, screenshot tabel | Screenshot Postman, keluaran `pytest -v` | Screenshot uji injeksi, cuplikan tabel petugas (tanpa data asli), contoh JSON semua endpoint | Keluaran EXPLAIN, `bench/hasil_*.json`, tabel perbandingan |
| Bagian slide (maks 12) | 1–2 (kasus, ERD) | 3–4 (arsitektur, demo API & transaksi) | 5–7 (temuan keamanan, interoperabilitas) | 8–10 (performa), 11 (rekomendasi), 12 (penutup) |
| Waktu bicara | ±5 menit | ±5 menit | ±5 menit | ±5 menit |

## Tugas bersama (semua anggota)
- Refleksi individu 1 halaman: pelajaran teknis + nilai amanah/shidiq (`docs/REFLEKSI_TEMPLATE.md`).
- Latihan presentasi 1 kali; siapkan rekaman demo cadangan.
- Review silang: Anggota 1 ↔ 2, Anggota 3 ↔ 4.

## Urutan kerja hari ini (Senin 14 Desember)
1. **Sekarang–17.00**: Semua clone repo, jalankan README langkah 1–5 di laptop masing-masing.
2. **17.00–19.00**: Masing-masing mengerjakan bagian sendiri + commit.
3. **19.00–21.00**: Anggota 4 mengukur performa (butuh DB & API sudah berjalan dari A1/A2); Anggota 3 mengumpulkan bukti keamanan.
4. **21.00–22.30**: Gabung laporan (`docs/LAPORAN_EVALUASI.md`), buat slide, isi refleksi.
5. **22.30–23.30**: Push final, cek repo bersih (tanpa `.env`), unggah/tautkan di SPADA **sebelum 23.59**.

> Catatan: kalau dosen menetapkan nomor kelompok/kasus lain di kelas Anda, tukar nama tabel & endpoint dengan kasus tersebut; struktur kerja dan bukti evaluasi tetap sama.

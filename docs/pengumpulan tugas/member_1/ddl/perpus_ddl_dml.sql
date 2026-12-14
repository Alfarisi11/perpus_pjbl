-- =====================================================
-- DATABASE PERPUSTAKAAN KAMPUS
-- Gabungan DDL (database dan tabel) + DML (data awal)
-- Sumber: sql/01_schema.sql dan sql/02_seed.sql
-- Jalankan file ini satu kali pada database MySQL.
-- =====================================================

-- BAGIAN 1: DDL - MEMBUAT DATABASE
CREATE DATABASE IF NOT EXISTS perpus
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE perpus;

-- BAGIAN 2: DDL - MEMBUAT TABEL

CREATE TABLE anggota (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nama VARCHAR(100) NOT NULL,
  email VARCHAR(120) NOT NULL UNIQUE,
  no_hp VARCHAR(20),
  dibuat_pada DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE buku (
  id INT AUTO_INCREMENT PRIMARY KEY,
  judul VARCHAR(200) NOT NULL,
  penulis VARCHAR(120) NOT NULL,
  tahun_terbit SMALLINT,
  stok INT NOT NULL DEFAULT 0,
  CONSTRAINT chk_stok CHECK (stok >= 0)
) ENGINE=InnoDB;

CREATE TABLE peminjaman (
  id INT AUTO_INCREMENT PRIMARY KEY,
  id_buku INT NOT NULL,
  id_anggota INT NOT NULL,
  tgl_pinjam DATE NOT NULL,
  tgl_jatuh_tempo DATE NOT NULL,
  tgl_kembali DATE NULL,
  status ENUM('DIPINJAM','KEMBALI') NOT NULL DEFAULT 'DIPINJAM',
  CONSTRAINT fk_pinjam_buku FOREIGN KEY (id_buku) REFERENCES buku(id),
  CONSTRAINT fk_pinjam_anggota FOREIGN KEY (id_anggota) REFERENCES anggota(id)
) ENGINE=InnoDB;

CREATE TABLE denda (
  id INT AUTO_INCREMENT PRIMARY KEY,
  id_peminjaman INT NOT NULL UNIQUE,
  jumlah_hari INT NOT NULL,
  nominal INT NOT NULL,
  status_bayar ENUM('BELUM','LUNAS') NOT NULL DEFAULT 'BELUM',
  CONSTRAINT fk_denda_pinjam FOREIGN KEY (id_peminjaman) REFERENCES peminjaman(id)
) ENGINE=InnoDB;

CREATE TABLE petugas (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(50) NOT NULL UNIQUE,
  password_hash VARCHAR(100) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE log_audit (
  id INT AUTO_INCREMENT PRIMARY KEY,
  waktu DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  aksi VARCHAR(50) NOT NULL,
  detail VARCHAR(255)
) ENGINE=InnoDB;

-- BAGIAN 3: DML - MEMASUKKAN DATA AWAL ANGGOTA
INSERT INTO anggota (nama, email, no_hp) VALUES
 ('Siti Aisyah','siti@umg.ac.id','081200000001'),
 ('Muhammad Fadhil','fadhil@umg.ac.id','081200000002'),
 ('Nurul Hidayah','nurul@umg.ac.id','081200000003');

-- BAGIAN 4: DML - MEMASUKKAN DATA AWAL BUKU
INSERT INTO buku (judul, penulis, tahun_terbit, stok) VALUES
 ('Basis Data','Elmasri & Navathe',2016,3),
 ('Pemrograman Python','Budi Raharjo',2021,2),
 ('Jaringan Komputer','Andrew Tanenbaum',2011,1),
 ('Tafsir Al-Qur''an Ṣaḥīḥ','Kemenag',2019,2);

-- CATATAN:
-- Tabel peminjaman, denda, dan log_audit belum diisi data awal.
-- Tabel petugas dibuat, tetapi akun petugas dibuat terpisah melalui
-- script sql/buat_petugas.py agar password disimpan dalam bentuk hash bcrypt.

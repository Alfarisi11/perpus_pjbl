USE perpus;
INSERT INTO anggota (nama, email, no_hp) VALUES
 ('Siti Aisyah','siti@umg.ac.id','081200000001'),
 ('Muhammad Fadhil','fadhil@umg.ac.id','081200000002'),
 ('Nurul Hidayah','nurul@umg.ac.id','081200000003');
INSERT INTO buku (judul, penulis, tahun_terbit, stok) VALUES
 ('Basis Data','Elmasri & Navathe',2016,3),
 ('Pemrograman Python','Budi Raharjo',2021,2),
 ('Jaringan Komputer','Andrew Tanenbaum',2011,1),
 ('Tafsir Al-Qur''an Ṣaḥīḥ','Kemenag',2019,2);
-- petugas dibuat lewat: python sql/buat_petugas.py  (hash bcrypt, bukan teks asli)

"""Mengisi data besar (default 200.000 peminjaman) agar EXPLAIN dan uji beban bermakna.
Jalankan SEBELUM pengukuran 'sebelum perbaikan'. Butuh user dengan hak INSERT."""
import os, random, sys
from datetime import date, timedelta
import mysql.connector
from dotenv import load_dotenv
load_dotenv()
N = int(sys.argv[1]) if len(sys.argv) > 1 else 200000
cn = mysql.connector.connect(host=os.getenv("DB_HOST"), user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"), database=os.getenv("DB_NAME"))
cur = cn.cursor()
cur.executemany("INSERT INTO anggota (nama,email) VALUES (%s,%s)",
    [(f"Anggota {i}", f"anggota{i}@contoh.id") for i in range(1000, 3000)])
cur.executemany("INSERT INTO buku (judul,penulis,tahun_terbit,stok) VALUES (%s,%s,%s,%s)",
    [(f"Buku {i}", f"Penulis {i%50}", 2000+i%25, 5) for i in range(500)])
cn.commit()
cur.execute("SELECT id FROM anggota"); a = [r[0] for r in cur.fetchall()]
cur.execute("SELECT id FROM buku"); b = [r[0] for r in cur.fetchall()]
rows = []
for _ in range(N):
    t = date(2025,1,1) + timedelta(days=random.randint(0, 600))
    rows.append((random.choice(b), random.choice(a), t, t+timedelta(days=7), t+timedelta(days=5), 'KEMBALI'))
    if len(rows) == 5000:
        cur.executemany("INSERT INTO peminjaman (id_buku,id_anggota,tgl_pinjam,tgl_jatuh_tempo,tgl_kembali,status) VALUES (%s,%s,%s,%s,%s,%s)", rows)
        cn.commit(); rows = []
if rows:
    cur.executemany("INSERT INTO peminjaman (id_buku,id_anggota,tgl_pinjam,tgl_jatuh_tempo,tgl_kembali,status) VALUES (%s,%s,%s,%s,%s,%s)", rows)
    cn.commit()
print("selesai:", N, "baris peminjaman")

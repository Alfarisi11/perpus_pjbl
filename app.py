"""API Perpustakaan Kampus (Flask + MySQL). Semua endpoint di bawah /api/v1."""
import os
from datetime import date, datetime, timedelta
from decimal import Decimal

import bcrypt
from flask import Flask, jsonify, request
from mysql.connector import errors as dberr

import db

app = Flask(__name__)
app.json.ensure_ascii = False  # teks Indonesia & karakter khusus tampil apa adanya

LAMA_PINJAM = int(os.getenv("LAMA_PINJAM_HARI", "7"))
DENDA_PER_HARI = int(os.getenv("DENDA_PER_HARI", "1000"))


# ---------- kontrak respons yang seragam ----------
def _clean(v):
    if isinstance(v, (date, datetime)):
        return v.isoformat()          # ISO 8601
    if isinstance(v, Decimal):
        return float(v)
    return v

def clean(rows):
    if isinstance(rows, list):
        return [clean(r) for r in rows]
    if isinstance(rows, dict):
        return {k: _clean(v) for k, v in rows.items()}
    return rows

def ok(data, status=200, meta=None):
    body = {"data": clean(data)}
    if meta:
        body["meta"] = meta
    return jsonify(body), status

def err(code, message, status):
    return jsonify({"error": {"code": code, "message": message}}), status

class ApiError(Exception):
    def __init__(self, code, message, status):
        self.code, self.message, self.status = code, message, status

@app.errorhandler(ApiError)
def _api_error(e):
    return err(e.code, e.message, e.status)

@app.errorhandler(404)
def _404(e):
    return err("TIDAK_DITEMUKAN", "Sumber daya tidak ditemukan", 404)

@app.errorhandler(405)
def _405(e):
    return err("METODE_TIDAK_DIIZINKAN", "Metode HTTP tidak diizinkan", 405)

@app.errorhandler(Exception)
def _500(e):  # jangan bocorkan detail internal ke client
    app.logger.exception(e)
    return err("GALAT_SERVER", "Terjadi kesalahan pada server", 500)


# ---------- validasi & utilitas ----------
def body():
    d = request.get_json(silent=True)
    if not isinstance(d, dict):
        raise ApiError("BODY_TIDAK_VALID", "Body harus berupa JSON object", 400)
    return d

def need(d, field, tipe=str, maks=None):
    v = d.get(field)
    if v is None or (tipe is str and not str(v).strip()):
        raise ApiError("INPUT_TIDAK_VALID", f"Field '{field}' wajib diisi", 400)
    if not isinstance(v, tipe) or isinstance(v, bool):
        raise ApiError("INPUT_TIDAK_VALID", f"Field '{field}' bertipe salah", 400)
    if maks and tipe is str and len(v) > maks:
        raise ApiError("INPUT_TIDAK_VALID", f"Field '{field}' maksimal {maks} karakter", 400)
    return v.strip() if tipe is str else v

def paging():
    try:
        page = max(int(request.args.get("page", 1)), 1)
        per = min(max(int(request.args.get("per_page", 20)), 1), 100)
    except ValueError:
        raise ApiError("PARAMETER_TIDAK_VALID", "page/per_page harus angka", 400)
    return page, per, (page - 1) * per


# ---------- 1. BUKU (CRUD lengkap: 5 endpoint) ----------
@app.get("/api/v1/buku")
def list_buku():
    page, per, off = paging()
    q = request.args.get("q", "").strip()
    like = f"%{q}%"
    rows = db.query("SELECT id, judul, penulis, tahun_terbit, stok FROM buku "
                    "WHERE judul LIKE %s OR penulis LIKE %s ORDER BY id LIMIT %s OFFSET %s",
                    (like, like, per, off))
    total = db.query("SELECT COUNT(*) AS n FROM buku WHERE judul LIKE %s OR penulis LIKE %s",
                     (like, like), one=True)["n"]
    return ok(rows, meta={"page": page, "per_page": per, "total": total})

@app.get("/api/v1/buku/<int:id>")
def detail_buku(id):
    r = db.query("SELECT id, judul, penulis, tahun_terbit, stok FROM buku WHERE id=%s", (id,), one=True)
    if not r:
        raise ApiError("BUKU_TIDAK_ADA", "Buku tidak ditemukan", 404)
    return ok(r)

@app.post("/api/v1/buku")
def tambah_buku():
    d = body()
    judul, penulis = need(d, "judul", str, 200), need(d, "penulis", str, 120)
    stok = need(d, "stok", int)
    if stok < 0:
        raise ApiError("INPUT_TIDAK_VALID", "stok tidak boleh negatif", 400)
    tahun = d.get("tahun_terbit")
    new_id, _ = db.execute("INSERT INTO buku (judul, penulis, tahun_terbit, stok) VALUES (%s,%s,%s,%s)",
                           (judul, penulis, tahun, stok))
    db.execute("INSERT INTO log_audit (aksi, detail) VALUES (%s,%s)", ("TAMBAH_BUKU", f"id={new_id}"))
    return ok({"id": new_id}, 201)

@app.put("/api/v1/buku/<int:id>")
def ubah_buku(id):
    d = body()
    judul, penulis = need(d, "judul", str, 200), need(d, "penulis", str, 120)
    stok = need(d, "stok", int)
    if stok < 0:
        raise ApiError("INPUT_TIDAK_VALID", "stok tidak boleh negatif", 400)
    if not db.query("SELECT id FROM buku WHERE id=%s", (id,), one=True):
        raise ApiError("BUKU_TIDAK_ADA", "Buku tidak ditemukan", 404)
    db.execute("UPDATE buku SET judul=%s, penulis=%s, tahun_terbit=%s, stok=%s WHERE id=%s",
               (judul, penulis, d.get("tahun_terbit"), stok, id))
    db.execute("INSERT INTO log_audit (aksi, detail) VALUES (%s,%s)", ("UBAH_BUKU", f"id={id}"))
    return ok({"id": id})

@app.delete("/api/v1/buku/<int:id>")
def hapus_buku(id):
    try:
        _, n = db.execute("DELETE FROM buku WHERE id=%s", (id,))
    except dberr.IntegrityError:
        raise ApiError("BUKU_MASIH_DIPAKAI", "Buku masih memiliki riwayat peminjaman", 409)
    if n == 0:
        raise ApiError("BUKU_TIDAK_ADA", "Buku tidak ditemukan", 404)
    db.execute("INSERT INTO log_audit (aksi, detail) VALUES (%s,%s)", ("HAPUS_BUKU", f"id={id}"))
    return "", 204


# ---------- 2. ANGGOTA ----------
@app.get("/api/v1/anggota")
def list_anggota():
    page, per, off = paging()
    rows = db.query("SELECT id, nama, email, no_hp, dibuat_pada FROM anggota ORDER BY id LIMIT %s OFFSET %s",
                    (per, off))
    total = db.query("SELECT COUNT(*) AS n FROM anggota", one=True)["n"]
    return ok(rows, meta={"page": page, "per_page": per, "total": total})

@app.post("/api/v1/anggota")
def tambah_anggota():
    d = body()
    nama, email = need(d, "nama", str, 100), need(d, "email", str, 120)
    if "@" not in email:
        raise ApiError("INPUT_TIDAK_VALID", "Format email tidak valid", 400)
    try:
        new_id, _ = db.execute("INSERT INTO anggota (nama, email, no_hp) VALUES (%s,%s,%s)",
                               (nama, email, d.get("no_hp")))
    except dberr.IntegrityError:
        raise ApiError("EMAIL_SUDAH_ADA", "Email sudah terdaftar", 409)
    return ok({"id": new_id}, 201)

@app.get("/api/v1/anggota/<int:id>/riwayat")
def riwayat_anggota(id):
    if not db.query("SELECT id FROM anggota WHERE id=%s", (id,), one=True):
        raise ApiError("ANGGOTA_TIDAK_ADA", "Anggota tidak ditemukan", 404)
    rows = db.query("SELECT p.id, b.judul, p.tgl_pinjam, p.tgl_jatuh_tempo, p.tgl_kembali, p.status "
                    "FROM peminjaman p JOIN buku b ON b.id = p.id_buku "
                    "WHERE p.id_anggota=%s ORDER BY p.tgl_pinjam DESC LIMIT 100", (id,))
    return ok(rows)


# ---------- 3. TRANSAKSI: pinjam & kembali ----------
@app.post("/api/v1/peminjaman")
def pinjam():
    d = body()
    id_buku, id_anggota = need(d, "id_buku", int), need(d, "id_anggota", int)
    if not db.query("SELECT id FROM anggota WHERE id=%s", (id_anggota,), one=True):
        raise ApiError("ANGGOTA_TIDAK_ADA", "Anggota tidak ditemukan", 404)
    hari_ini = date.today()
    with db.transaction() as cur:  # atomik: stok turun + peminjaman tercatat, atau batal semua
        cur.execute("UPDATE buku SET stok = stok - 1 WHERE id=%s AND stok > 0", (id_buku,))
        if cur.rowcount == 0:
            cur.execute("SELECT id FROM buku WHERE id=%s", (id_buku,))
            if cur.fetchone() is None:
                raise ApiError("BUKU_TIDAK_ADA", "Buku tidak ditemukan", 404)
            raise ApiError("STOK_HABIS", "Stok buku habis", 409)
        cur.execute("INSERT INTO peminjaman (id_buku, id_anggota, tgl_pinjam, tgl_jatuh_tempo) "
                    "VALUES (%s,%s,%s,%s)",
                    (id_buku, id_anggota, hari_ini, hari_ini + timedelta(days=LAMA_PINJAM)))
        new_id = cur.lastrowid
        cur.execute("INSERT INTO log_audit (aksi, detail) VALUES (%s,%s)", ("PINJAM", f"id={new_id}"))
    return ok({"id": new_id, "tgl_jatuh_tempo": hari_ini + timedelta(days=LAMA_PINJAM)}, 201)

@app.post("/api/v1/peminjaman/<int:id>/kembali")
def kembali(id):
    hari_ini = date.today()
    with db.transaction() as cur:
        cur.execute("SELECT id, id_buku, tgl_jatuh_tempo, status FROM peminjaman WHERE id=%s FOR UPDATE", (id,))
        p = cur.fetchone()
        if not p:
            raise ApiError("PEMINJAMAN_TIDAK_ADA", "Peminjaman tidak ditemukan", 404)
        if p["status"] == "KEMBALI":
            raise ApiError("SUDAH_DIKEMBALIKAN", "Buku sudah dikembalikan", 409)
        cur.execute("UPDATE peminjaman SET status='KEMBALI', tgl_kembali=%s WHERE id=%s", (hari_ini, id))
        cur.execute("UPDATE buku SET stok = stok + 1 WHERE id=%s", (p["id_buku"],))
        telat = max((hari_ini - p["tgl_jatuh_tempo"]).days, 0)
        nominal = telat * DENDA_PER_HARI
        if telat > 0:
            cur.execute("INSERT INTO denda (id_peminjaman, jumlah_hari, nominal) VALUES (%s,%s,%s)",
                        (id, telat, nominal))
    return ok({"id": id, "hari_terlambat": telat, "denda": nominal})

@app.get("/api/v1/peminjaman")
def list_peminjaman():
    page, per, off = paging()
    rows = db.query("SELECT id, id_buku, id_anggota, tgl_pinjam, tgl_jatuh_tempo, tgl_kembali, status "
                    "FROM peminjaman ORDER BY id DESC LIMIT %s OFFSET %s", (per, off))
    total = db.query("SELECT COUNT(*) AS n FROM peminjaman", one=True)["n"]
    return ok(rows, meta={"page": page, "per_page": per, "total": total})

@app.get("/api/v1/denda")
def list_denda():
    rows = db.query("SELECT d.id, d.id_peminjaman, a.nama, d.jumlah_hari, d.nominal, d.status_bayar "
                    "FROM denda d JOIN peminjaman p ON p.id = d.id_peminjaman "
                    "JOIN anggota a ON a.id = p.id_anggota ORDER BY d.id DESC LIMIT 100")
    return ok(rows)


# ---------- 4. LAPORAN (bahan uji performa: N+1 vs JOIN) ----------
@app.get("/api/v1/laporan/jumlah-pinjam")
def laporan_jumlah_pinjam():
    page, per, off = paging()
    if request.args.get("mode") == "n1":
        # VERSI LAMBAT (sengaja) untuk bukti "sebelum": 1 + N query
        anggota = db.query("SELECT id, nama FROM anggota ORDER BY id LIMIT %s OFFSET %s", (per, off))
        for a in anggota:
            a["jumlah_pinjam"] = db.query("SELECT COUNT(*) AS n FROM peminjaman WHERE id_anggota=%s",
                                          (a["id"],), one=True)["n"]
        return ok(anggota, meta={"page": page, "per_page": per, "mode": "n1"})
    # VERSI PERBAIKAN: satu query JOIN + GROUP BY
    rows = db.query("SELECT a.id, a.nama, COUNT(p.id) AS jumlah_pinjam FROM "
                    "(SELECT id, nama FROM anggota ORDER BY id LIMIT %s OFFSET %s) a "
                    "LEFT JOIN peminjaman p ON p.id_anggota = a.id GROUP BY a.id, a.nama ORDER BY a.id",
                    (per, off))
    return ok(rows, meta={"page": page, "per_page": per, "mode": "join"})


# ---------- 5. AUTH: bukti hash bcrypt ----------
@app.post("/api/v1/auth/login")
def login():
    d = body()
    u, pw = need(d, "username", str, 50), need(d, "password", str, 200)
    r = db.query("SELECT id, password_hash FROM petugas WHERE username = %s", (u,), one=True)
    if not r or not bcrypt.checkpw(pw.encode(), r["password_hash"].encode()):
        raise ApiError("LOGIN_GAGAL", "Username atau kata sandi salah", 401)
    db.execute("INSERT INTO log_audit (aksi, detail) VALUES (%s,%s)", ("LOGIN", f"petugas={r['id']}"))
    return ok({"id": r["id"], "username": u})


if __name__ == "__main__":
    app.run(debug=False, port=5000)

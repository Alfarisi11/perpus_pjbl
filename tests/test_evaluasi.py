"""Uji otomatis: fungsional, transaksi (sukses & rollback), keamanan, interoperabilitas.
Jalankan: pytest -v   (butuh MySQL hidup dan .env terisi). Simpan keluarannya sebagai bukti laporan."""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import pytest
from app import app

@pytest.fixture
def c():
    app.testing = True
    return app.test_client()

def buku_baru(c, stok=1, judul="Uji Buku"):
    r = c.post("/api/v1/buku", json={"judul": judul, "penulis": "Penguji", "stok": stok})
    assert r.status_code == 201
    return r.get_json()["data"]["id"]

# ---------- fungsional ----------
def test_crud_buku(c):
    i = buku_baru(c, 2)
    assert c.get(f"/api/v1/buku/{i}").status_code == 200
    assert c.put(f"/api/v1/buku/{i}", json={"judul": "Baru", "penulis": "X", "stok": 5}).status_code == 200
    assert c.delete(f"/api/v1/buku/{i}").status_code == 204
    assert c.get(f"/api/v1/buku/{i}").status_code == 404

def test_validasi_input(c):
    assert c.post("/api/v1/buku", json={"judul": "", "penulis": "X", "stok": 1}).status_code == 400
    assert c.post("/api/v1/buku", json={"judul": "A", "penulis": "X", "stok": -1}).status_code == 400
    assert c.post("/api/v1/buku", data="bukan json").status_code == 400

def test_transaksi_sukses_dan_rollback(c):
    i = buku_baru(c, 1)
    r = c.post("/api/v1/peminjaman", json={"id_buku": i, "id_anggota": 1})
    assert r.status_code == 201
    pid = r.get_json()["data"]["id"]
    assert c.get(f"/api/v1/buku/{i}").get_json()["data"]["stok"] == 0
    # stok habis -> 409 dan tidak ada baris peminjaman baru (rollback)
    total_sebelum = c.get("/api/v1/peminjaman").get_json()["meta"]["total"]
    r2 = c.post("/api/v1/peminjaman", json={"id_buku": i, "id_anggota": 1})
    assert r2.status_code == 409 and r2.get_json()["error"]["code"] == "STOK_HABIS"
    assert c.get("/api/v1/peminjaman").get_json()["meta"]["total"] == total_sebelum
    # kembali -> stok pulih; dua kali -> 409
    assert c.post(f"/api/v1/peminjaman/{pid}/kembali").status_code == 200
    assert c.get(f"/api/v1/buku/{i}").get_json()["data"]["stok"] == 1
    assert c.post(f"/api/v1/peminjaman/{pid}/kembali").status_code == 409

# ---------- keamanan ----------
PAYLOAD = "' OR '1'='1"

def test_sqli_parameter_query(c):
    r = c.get("/api/v1/buku", query_string={"q": PAYLOAD})
    assert r.status_code == 200
    assert r.get_json()["data"] == []          # diperlakukan sebagai data, bukan perintah SQL

def test_sqli_login(c):
    r = c.post("/api/v1/auth/login", json={"username": PAYLOAD, "password": PAYLOAD})
    assert r.status_code == 401

def test_login_hash_bcrypt(c):
    assert c.post("/api/v1/auth/login", json={"username": "admin", "password": "Rahasia#2026"}).status_code == 200
    assert c.post("/api/v1/auth/login", json={"username": "admin", "password": "salah"}).status_code == 401

def test_error_tidak_bocorkan_detail(c):
    r = c.get("/api/v1/tidak-ada")
    assert "Traceback" not in r.get_data(as_text=True)

# ---------- interoperabilitas ----------
def test_format_error_seragam(c):
    for r in (c.get("/api/v1/buku/999999"), c.post("/api/v1/buku", json={}),
              c.get("/api/v1/tidak-ada"), c.delete("/api/v1/anggota")):
        e = r.get_json()["error"]
        assert set(e) == {"code", "message"}

def test_charset_utf8mb4(c):
    judul = "Tafsir Ṣaḥīḥ — “Ilmu” 日本語 😀"
    i = buku_baru(c, 1, judul)
    assert c.get(f"/api/v1/buku/{i}").get_json()["data"]["judul"] == judul

def test_tanggal_iso8601(c):
    i = buku_baru(c, 1)
    pid = c.post("/api/v1/peminjaman", json={"id_buku": i, "id_anggota": 1}).get_json()["data"]["id"]
    rows = c.get("/api/v1/anggota/1/riwayat").get_json()["data"]
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", rows[0]["tgl_pinjam"])
    c.post(f"/api/v1/peminjaman/{pid}/kembali")

def test_meta_paginasi(c):
    m = c.get("/api/v1/buku?per_page=2").get_json()["meta"]
    assert {"page", "per_page", "total"} <= set(m)

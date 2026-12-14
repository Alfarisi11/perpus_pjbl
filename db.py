"""Lapisan akses data: connection pool + helper query berparameter + transaksi."""
import os
from contextlib import contextmanager
import mysql.connector
from mysql.connector import pooling
from dotenv import load_dotenv

load_dotenv()  # kredensial dari .env, bukan dari kode

_pool = None

def pool():
    global _pool
    if _pool is None:
        _pool = pooling.MySQLConnectionPool(
            pool_name="app", pool_size=5,
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER"), password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME"), charset="utf8mb4",
            collation="utf8mb4_unicode_ci",
        )
    return _pool

def query(sql, params=(), one=False):
    """SELECT berparameter -> list[dict] (atau satu dict)."""
    cn = pool().get_connection()
    try:
        cur = cn.cursor(dictionary=True)
        cur.execute(sql, params)
        rows = cur.fetchall()
        return (rows[0] if rows else None) if one else rows
    finally:
        cn.close()  # kembali ke pool

def execute(sql, params=()):
    """INSERT/UPDATE/DELETE tunggal, commit otomatis. Mengembalikan (lastrowid, rowcount)."""
    cn = pool().get_connection()
    try:
        cur = cn.cursor()
        cur.execute(sql, params)
        cn.commit()
        return cur.lastrowid, cur.rowcount
    finally:
        cn.close()

@contextmanager
def transaction():
    """with transaction() as cur: ... -> commit bila sukses, rollback bila ada error."""
    cn = pool().get_connection()
    try:
        cn.start_transaction()
        cur = cn.cursor(dictionary=True)
        yield cur
        cn.commit()
    except Exception:
        cn.rollback()
        raise
    finally:
        cn.close()

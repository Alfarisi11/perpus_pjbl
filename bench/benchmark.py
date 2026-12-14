"""Ukur waktu respons endpoint (rata-rata, p95, % error) pada N pengguna bersamaan.
Pakai (server jalan di :5000):
  python bench/benchmark.py "/api/v1/laporan/jumlah-pinjam?mode=n1" sebelum
  python bench/benchmark.py "/api/v1/laporan/jumlah-pinjam"         sesudah
Hasil disimpan ke bench/hasil_<label>.json -> salin angkanya ke tabel laporan. Jangan dirangkai/diubah."""
import json, statistics, sys, time
from concurrent.futures import ThreadPoolExecutor
import requests

path, label = sys.argv[1], sys.argv[2]
USERS = int(sys.argv[3]) if len(sys.argv) > 3 else 50
REQ_PER_USER = int(sys.argv[4]) if len(sys.argv) > 4 else 5
URL = "http://127.0.0.1:5000" + path

def one(_):
    t = time.perf_counter()
    try:
        ok = requests.get(URL, timeout=30).status_code == 200
    except Exception:
        ok = False
    return (time.perf_counter() - t) * 1000, ok

with ThreadPoolExecutor(USERS) as ex:
    hasil = list(ex.map(one, range(USERS * REQ_PER_USER)))
ms = sorted(h[0] for h in hasil)
out = {"label": label, "url": path, "pengguna": USERS, "total_request": len(ms),
       "rata_rata_ms": round(statistics.mean(ms), 1),
       "p95_ms": round(ms[int(len(ms) * 0.95) - 1], 1),
       "persen_error": round(100 * sum(1 for h in hasil if not h[1]) / len(hasil), 2)}
json.dump(out, open(f"bench/hasil_{label}.json", "w"), indent=2)
print(json.dumps(out, indent=2))

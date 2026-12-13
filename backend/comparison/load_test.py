"""Load test: many clients place orders at the same time through POST /api/orders/.

The server must be running. For each number of parallel clients (1, 8, 32) and
each variant, it sends 400 orders and measures orders per second and the
response time (median and 95th percentile). Variants A and B alternate in
blocks, 3 blocks each, so both see the same machine conditions.

Run from backend/ (server on port 8000):
    python -m comparison.load_test [http://127.0.0.1:8000]
Results: comparison/results/load_test.json
"""
import http.client
import json
import os
import random
import statistics
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

CLIENTS = [1, 8, 32]
REQUESTS_PER_BLOCK = 400
BLOCKS = 3
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "load_test.json")
DISCOUNTS = ["none", "procent:10", "fix:50", "bundle", "blackfriday"]
PAYMENTS = ["card", "ramburs", "kerven_card", "rate:6"]

_local = threading.local()


def _conn(host, port):
    c = getattr(_local, "conn", None)
    if c is None:
        c = http.client.HTTPConnection(host, port, timeout=30)
        _local.conn = c
    return c


def one_order(host, port, body):
    t0 = time.perf_counter()
    for attempt in range(2):
        c = _conn(host, port)
        try:
            c.request("POST", "/api/orders/", body, {"Content-Type": "application/json"})
            r = c.getresponse()
            r.read()
            ok = r.status == 201
            break
        except (http.client.HTTPException, OSError):
            c.close()
            _local.conn = None
            ok = False
    return time.perf_counter() - t0, ok


def bodies(variant, n, seed):
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        items = [{"product_id": rnd.randint(1, 20), "qty": rnd.randint(1, 3)}
                 for _ in range(rnd.randint(1, 4))]
        out.append(json.dumps({
            "variant": variant, "name": "loadtest", "phone": "", "address": "",
            "discount_code": rnd.choice(DISCOUNTS), "payment_method": rnd.choice(PAYMENTS),
            "items": items,
        }))
    return out


def block(host, port, variant, clients, seed):
    reqs = bodies(variant, REQUESTS_PER_BLOCK, seed)
    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=clients) as pool:
        results = list(pool.map(lambda b: one_order(host, port, b), reqs))
    wall = time.perf_counter() - t0
    lat = [r[0] * 1000 for r in results]
    errors = sum(1 for r in results if not r[1])
    return {"throughput": len(reqs) / wall, "latencies_ms": lat, "errors": errors}


def pct(values, p):
    values = sorted(values)
    return values[min(len(values) - 1, int(round((len(values) - 1) * p / 100.0)))]


def run(url="http://127.0.0.1:8000"):
    u = urlparse(url)
    host, port = u.hostname, u.port or 80
    # warm-up
    for v in "AB":
        block(host, port, v, 4, seed=0)
    res = {"url": url, "requests_per_block": REQUESTS_PER_BLOCK, "blocks": BLOCKS, "levels": []}
    for clients in CLIENTS:
        data = {"A": [], "B": []}
        for b in range(BLOCKS):
            order = ["A", "B"] if b % 2 == 0 else ["B", "A"]
            for v in order:
                data[v].append(block(host, port, v, clients, seed=1000 * clients + b))
        level = {"clients": clients}
        for v in "AB":
            lat = [x for blk in data[v] for x in blk["latencies_ms"]]
            level[v] = {
                "throughput_median": round(statistics.median(blk["throughput"] for blk in data[v]), 1),
                "latency_median_ms": round(statistics.median(lat), 2),
                "latency_p95_ms": round(pct(lat, 95), 2),
                "errors": sum(blk["errors"] for blk in data[v]),
            }
        res["levels"].append(level)
        print("  %2d clients   A: %6.1f orders/s, median %6.1f ms, p95 %6.1f ms   "
              "B: %6.1f orders/s, median %6.1f ms, p95 %6.1f ms   errors %d/%d" % (
                  clients, level["A"]["throughput_median"], level["A"]["latency_median_ms"],
                  level["A"]["latency_p95_ms"], level["B"]["throughput_median"],
                  level["B"]["latency_median_ms"], level["B"]["latency_p95_ms"],
                  level["A"]["errors"], level["B"]["errors"]))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=2)
    print("Saved: comparison/results/load_test.json")
    print("Delete the test orders: python manage.py shell -c \"from orders.models import Order; "
          "Order.objects.filter(full_name='loadtest').delete()\"")
    return res


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000")

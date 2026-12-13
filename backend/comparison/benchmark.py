"""Speed of the two variants, measured several times.

Part 1, logic only: the order is processed in memory, for carts of 1, 10, 100
and 1000 products. 100 orders per run, 30 runs per variant; A and B are run in
turns (random order each run) so both see the same machine conditions.

Part 2, with the database: every order is also saved (Variant A inside its
function, Variant B through the repository). 20 orders per run, 30 runs.

Results: median and 95th percentile time per order, and a Mann-Whitney p-value
(needs scipy, optional), in comparison/results/benchmark.json.
Run from backend/: python manage.py benchmark
"""
import gc
import json
import os
import platform
import random
import statistics
import time

from comparison.cu_sabloane import services
from comparison.fara_sabloane import monolit

RUNS = 30
ORDERS_PER_RUN = 100
CART_SIZES = [1, 10, 100, 1000]
DISCOUNTS = ["none", "procent:10", "fix:50", "bundle", "blackfriday"]
PAYMENTS = ["card", "ramburs", "kerven_card", "rate:6"]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "benchmark.json")

VARIANTS = {
    "A": lambda items, d, p: monolit.proceseaza_comanda(items, d, p),
    "B": lambda items, d, p: services.proceseaza_comanda(items, d, p),
}


def make_orders(n, size, seed):
    rnd = random.Random(seed)
    orders = []
    for _ in range(n):
        items = [{"name": "Produs %d" % rnd.randint(1, 20), "price": rnd.randint(19, 3000),
                  "qty": rnd.randint(1, 3)} for _ in range(size)]
        orders.append((items, rnd.choice(DISCOUNTS), rnd.choice(PAYMENTS)))
    return orders


def percentile(values, p):
    values = sorted(values)
    k = (len(values) - 1) * p / 100.0
    lo, hi = int(k), min(int(k) + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (k - lo)


def p_value(a, b):
    """Mann-Whitney U test, two-sided: below 0.05 means the difference is not chance."""
    try:
        from scipy.stats import mannwhitneyu
    except ImportError:
        return None
    return float(mannwhitneyu(a, b, alternative="two-sided").pvalue)


def summary(samples_us):
    return {
        "median_us": round(statistics.median(samples_us), 2),
        "p95_us": round(percentile(samples_us, 95), 2),
        "min_us": round(min(samples_us), 2),
        "runs": len(samples_us),
    }


def time_runs(funcs, orders, runs, seed):
    """funcs: {name: f(items, discount, payment)}; returns µs per order for each run."""
    rnd = random.Random(seed)
    samples = {name: [] for name in funcs}
    for name, f in funcs.items():  # warm-up
        for o in orders[:10]:
            f(*o)
    for _ in range(runs):
        names = list(funcs)
        rnd.shuffle(names)
        for name in names:
            f = funcs[name]
            gc.collect()
            gc.disable()
            t0 = time.perf_counter_ns()
            for o in orders:
                f(*o)
            t1 = time.perf_counter_ns()
            gc.enable()
            samples[name].append((t1 - t0) / 1000.0 / len(orders))
    return samples


def logic_only(log=print):
    out = []
    for size in CART_SIZES:
        orders = make_orders(ORDERS_PER_RUN, size, seed=size)
        samples = time_runs(VARIANTS, orders, RUNS, seed=size)
        row = {"cart_size": size, "A": summary(samples["A"]), "B": summary(samples["B"])}
        row["B_over_A"] = round(row["B"]["median_us"] / row["A"]["median_us"], 2)
        row["p_value"] = p_value(samples["A"], samples["B"])
        out.append(row)
        log("  cart %4d   A median %9.1f µs (p95 %9.1f)   B median %9.1f µs (p95 %9.1f)   B/A %.2f   p=%s" % (
            size, row["A"]["median_us"], row["A"]["p95_us"],
            row["B"]["median_us"], row["B"]["p95_us"], row["B_over_A"],
            "%.2g" % row["p_value"] if row["p_value"] is not None else "n/a"))
    return out


def with_database(log=print, runs=RUNS, orders_per_run=20):
    from django.db import connection

    from comparison.cu_sabloane.repositories import DjangoOrderRepository
    from orders.models import Order

    client = {"name": "benchmark", "phone": "", "address": ""}
    funcs = {
        "A": lambda items, d, p: monolit.proceseaza_comanda(items, d, p, client, salveaza=True),
        "B": lambda items, d, p: services.proceseaza_comanda(
            items, d, p, client, repository=DjangoOrderRepository()),
    }
    orders = make_orders(orders_per_run, 3, seed=7)
    try:
        samples = time_runs(funcs, orders, runs, seed=7)
    finally:
        Order.objects.filter(full_name="benchmark").delete()
    row = {"cart_size": 3, "database": connection.vendor,
           "A": summary(samples["A"]), "B": summary(samples["B"])}
    row["B_over_A"] = round(row["B"]["median_us"] / row["A"]["median_us"], 3)
    row["p_value"] = p_value(samples["A"], samples["B"])
    log("  %s, cart 3   A median %.0f µs (p95 %.0f)   B median %.0f µs (p95 %.0f)   B/A %.3f   p=%s" % (
        connection.vendor, row["A"]["median_us"], row["A"]["p95_us"],
        row["B"]["median_us"], row["B"]["p95_us"], row["B_over_A"],
        "%.3f" % row["p_value"] if row["p_value"] is not None else "n/a"))
    return row


def machine():
    return {
        "python": platform.python_version(),
        "system": platform.platform(),
        "processor": platform.processor() or platform.machine(),
        "cpus": os.cpu_count(),
    }


def run(log=print, database=True):
    log("Part 1: logic only (in memory)")
    res = {"machine": machine(), "runs": RUNS, "orders_per_run": ORDERS_PER_RUN,
           "logic_only": logic_only(log)}
    if database:
        log("Part 2: with the database (each order is saved)")
        res["with_database"] = with_database(log)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=2)
    log("Saved: comparison/results/benchmark.json")
    return res

"""Stronger equivalence check: many random orders through both variants.

The same seed always gives the same orders, so the check is reproducible.
Run: python -m comparison.random_orders [count] [seed]   (default 200000 orders, seed 42)
"""
import random

from comparison.scenarios import la_fel

PRODUSE = [("Telefon", 1169), ("Laptop", 2379), ("Televizor", 1481), ("Casti", 244),
           ("Mouse", 120), ("Cablu", 19), ("Monitor", 868), ("Tableta", 999)]

# known codes, edge cases and unknown values (both variants must treat them the same)
REDUCERI = ["none", "", None, "procent:10", "procent:0", "procent:95", "procent:-5",
            "procent:abc", "fix:50", "fix:0", "fix:99999", "fix:", "bundle", "XMAS",
            "blackfriday"]
PLATI = ["card", "ramburs", "kerven_card", "bitcoin", "",
         "rate:3", "rate:6", "rate:12", "rate:5"]


def comanda_aleatoare(rnd):
    items = []
    for _ in range(rnd.randint(1, 6)):
        nume, pret = rnd.choice(PRODUSE)
        items.append({"name": nume, "price": pret, "qty": rnd.randint(1, 4)})
    return items, rnd.choice(REDUCERI), rnd.choice(PLATI)


def ruleaza(numar=200000, seed=42, afiseaza=True):
    rnd = random.Random(seed)
    diferite = []
    for i in range(numar):
        items, reducere, plata = comanda_aleatoare(rnd)
        ok, a, b = la_fel(items, reducere, plata)
        if not ok:
            diferite.append((i, reducere, plata, a, b))
    if afiseaza:
        print("Random orders: %d, identical: %d, different: %d (seed %d)"
              % (numar, numar - len(diferite), len(diferite), seed))
        for d in diferite[:3]:
            print("   different:", d)
    return {"orders": numar, "seed": seed, "different": len(diferite)}


if __name__ == "__main__":
    import sys
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200000
    sd = int(sys.argv[2]) if len(sys.argv) > 2 else 42
    raise SystemExit(0 if ruleaza(n, sd)["different"] == 0 else 1)

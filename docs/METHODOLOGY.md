# KERVEN – Experimental methodology (Milestone 2)

## 1. What is compared

One business feature of the KERVEN shop, **processing an order**, written twice:

| | Variant A – without patterns | Variant B – with patterns |
|---|---|---|
| Code | `backend/comparison/fara_sabloane/monolit.py` | `backend/comparison/cu_sabloane/` |
| Design | one function `proceseaza_comanda`, `if/elif` chains, saves to the database itself | Strategy (discounts, payments), Factory, Observer (notifications), Repository (saving), Service Layer (`OrderService`) |
| Entry point | `proceseaza_comanda(items, discount_code, payment_method, client=None, salveaza=False)` | `proceseaza_comanda(items, discount_code, payment_method, client=None, repository=None)` |

Both are used by the real shop: the checkout page sends the order to `POST /api/orders/`, which
runs Variant B by default or Variant A with `"variant": "A"` (`checkout.html?variant=A`), and
both save the order in PostgreSQL.

## 2. Functional equivalence (checked before any measurement)

A comparison is only fair if both variants do exactly the same thing.

| Check | What | Command |
|---|---|---|
| Fixed orders | 4 hand-written orders (percent discount + card, bundle + cash, fixed discount + KERVEN card, under the free-shipping limit) | `python -m comparison.scenarios` |
| Random orders | 200 000 random orders (seed 42): 1–6 products, every discount and payment code, malformed codes (`fix:`, `procent:abc`), unknown values (`XMAS`, `bitcoin`) | `python -m comparison.random_orders` |
| Database | the same order through the API with A and with B saves identical rows | demo / `orders` admin |

The results must be identical, except `order_id`, which the storage gives. A crash counts as a
difference. Variant A is the reference because it was written first.

## 3. Hypotheses (from Milestone 1)

| | We expected the pattern version (B) to have… |
|---|---|
| H1 | fewer existing lines edited when a new discount or payment type is added |
| H2 | lower cyclomatic complexity and a higher maintainability index |
| H3 | fewer components affected by one change |
| H4 (cost) | more files and lines of code, and to be slightly slower per order |

## 4. Experiment 1 – change effort (H1, H3)

Protocol: `backend/comparison/experiments/CHANGES.md`, committed **before** the changes were made.

- 5 realistic change requests: new discount (CR1), new payment method (CR2), new notification
  (CR3), changed shipping limits (CR4), and a cross-cutting rule the patterns were not designed
  for (CR5, the KERVEN card gives free shipping).
- Each change is made in both variants in separate commits, `[CRn-A]` and `[CRn-B]`.
- `measure_changes.py` reads those commits with `git diff -U0`, counting only the variant's own
  folder:
  - **existing lines edited or deleted**
  - **lines added**
  - **files touched**
  - **existing functions changed**: functions that already existed and got an edited or a new
    line inside them
  - **complexity of the existing code changed**: the sum of the cyclomatic complexity, before
    the change, of those functions. It shows how much working code had to be opened, understood
    and re-tested.
- After every change both variants must pass the equivalence checks again. A fix needed after a
  change is a separate commit (`Fix after CRn-…`) and is reported.

## 5. Experiment 2 – code metrics over time (H2, H4)

`radon` measures each variant before the changes and after each change: files, logical lines of
code, functions and methods, average and largest cyclomatic complexity, maintainability index
(average per file). Only functions and methods are counted. In M1 radon's class entries were
also counted as functions; this is corrected in M2.

## 6. Experiment 3 – speed (H4)

`python manage.py benchmark`

- **Logic only (in memory):** carts of 1, 10, 100 and 1000 products, 100 orders per run,
  30 runs per variant, A and B run in turns in a random order each run, the garbage collector
  off while timing, warm-up first.
- **With the database:** each order is also saved in PostgreSQL (A inside its function, B
  through the repository), 20 orders per run, 30 runs.
- Reported: median and 95th percentile time per order, the ratio B/A, and a two-sided
  Mann-Whitney U test (p < 0.05 means the difference is not chance).

`python -m comparison.load_test` (server running)

- Many clients order at the same time through `POST /api/orders/`: 1, 8 and 32 parallel
  clients, 400 orders per block, 3 blocks per variant, A and B alternating.
- Reported: orders per second (median of the 3 blocks), median and 95th percentile response time,
  errors. The whole load test was run twice.

## 7. Test machine for the M2 numbers

Linux virtual machine, 2 vCPU (Intel Xeon 2.1 GHz), 7 GB RAM, Python 3.13, Django 5,
PostgreSQL 16, gunicorn (2 workers × 4 threads). The load-test client ran on the same machine.

## 8. Reproducing everything

```bash
cd backend
python manage.py migrate
python manage.py compare                 # equivalence + metrics + change experiment (~10 s)
python manage.py benchmark               # speed, logic and database (~15 s)
python manage.py runserver               # in a second terminal, then:
python -m comparison.load_test           # load test (~1 min)
python -m comparison.results.make_charts # charts in comparison/results/charts/
```

All results are saved in `backend/comparison/results/` (JSON) and the charts in
`backend/comparison/results/charts/`.

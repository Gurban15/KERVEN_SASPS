# KERVEN – Preliminary results (Milestone 2)

How the numbers were produced: [METHODOLOGY.md](METHODOLOGY.md). Raw data:
`backend/comparison/results/*.json`. Charts: `backend/comparison/results/charts/`.

## 1. Equivalence

- 4 of 4 fixed orders and **200 000 of 200 000** random orders give identical results in A and B
  (after the two fixes below).
- The random test found **two real differences** that the 4 fixed orders never showed:
  1. **Variant B crashed on malformed discount codes** (`fix:`, `procent:abc`): 280 of 2000
     random orders. Variant A silently treated them as "no discount". Fixed in B (commit
     `10d2d0b`).
  2. **A rounding difference after CR2**: Variant B computed the instalment fee as
     `amount × 3 / 100`, Variant A as `amount × 0.03`. In floating point these round
     differently: 87 of 200 000 orders (0.04%) differed by 0.01 lei. A 2000-order run did not see
     it, a 5000-order run did. Fixed in B (commit `c662466`).

## 2. Change experiment (5 change requests)

| Change | Existing lines edited A / B | Lines added A / B | Files A / B | Complexity of existing code changed A / B |
|---|---|---|---|---|
| CR1 new discount | 0 / 0 | 5 / 12 | 1 / 2 | **27 / 6** |
| CR2 new payment method | 0 / 0 | 6 / 18 | 1 / 2 | **29 / 0** |
| CR3 new notification | 0 / 0 | 4 / 7 | 1 / 2 | **32 / 1** |
| CR4 shipping limits | 2 / 2 | 2 / 2 | 1 / 1 | 0 / 0 |
| CR5 KERVEN card → free shipping | **1 / 2** | 1 / 9 | 1 / 2 | 32 / 3 |
| **Total** | **3 / 4** | **18 / 48** | **5 / 9** | **120 / 10** |

![Complexity of existing code changed](../backend/comparison/results/charts/change_complexity.png)

- **Existing lines edited are almost the same** (3 vs 4). Adding an `elif` to Variant A is an
  insertion, not an edit. The M1 estimate ("12 lines in A, 1 in B") was **wrong**.
- **Where the new code goes is very different.** In A, every new rule (CR1, CR2, CR3, CR5) was
  written inside the same function, whose complexity was 27–32. In B, the code went into new
  small classes. The existing code that had to be opened had complexity 0–6. In total: 120 vs 10.
- **B needs more new code**: 48 vs 18 lines added, 9 vs 5 files touched.
- **CR5 went as predicted against the patterns**: B edited 2 lines in 2 files and changed the
  payment interface; A changed 1 condition.
- **Defects introduced by a change**: A 0, B 1 (the CR2 rounding difference, found by the
  equivalence test).

## 3. Code metrics over time

| | Before the changes A / B | After CR1–CR5 A / B |
|---|---|---|
| Largest function complexity | 27 / 6 | **33 / 7** |
| Average complexity per function | 27 / 1.55 | 33 / 1.50 |
| Logical lines of code | 71 / 173 | 82 / 200 |
| Files | 1 / 6 | 1 / 6 |
| Functions and methods | 1 / 38 | 1 / 46 |
| Maintainability index (0–100, per file) | – | 33.8 / 53.3 |

![Complexity growth](../backend/comparison/results/charts/complexity_growth.png)

The maintainability index depends heavily on comments: with the code comments it was 52.4 / 58.6, after removing all comments from the code it is 33.8 / 53.3. This is why we report it but do not rely on it. The table is measured on the experiment commits; the current code, without comments and docstrings, has 81 / 194 logical lines (radon counts a docstring as a line).

A's one function grows with every rule: 22 in M1, 27 after Sprint 2 (saving to the database), and
33 after the 5 changes. B's largest function stays at 6–7.

## 4. Speed

**Logic only** (median of 30 runs, µs per order):

| Products in cart | A | B | B / A | p-value |
|---|---|---|---|---|
| 1 | 3.7 | 7.4 | 2.01× | 3·10⁻¹¹ |
| 10 | 7.3 | 12.3 | 1.69× | 2·10⁻¹⁰ |
| 100 | 30.9 | 41.7 | 1.35× | 1·10⁻⁷ |
| 1000 | 257.3 | 339.7 | 1.32× | 2·10⁻⁵ |

**With PostgreSQL** (order saved, 3 products): A 2898 µs, B 2875 µs, B/A 0.99×, p = 0.33, which
means **no significant difference**.

![Speed ratio](../backend/comparison/results/charts/speed_ratio.png)

**Load test over HTTP** (orders per second, median of 3 blocks; two complete runs):

| Parallel clients | Run 1 A / B | Run 2 A / B | Median response time, run 2, A / B |
|---|---|---|---|
| 1 | 81 / 81 | 80 / 83 | 12.0 / 11.6 ms |
| 8 | 164 / 164 | 171 / 167 | 47.6 / 47.8 ms |
| 32 | 154 / 165 | 163 / 179 | 194 / 174 ms |

![Load test](../backend/comparison/results/charts/load_throughput.png)

- The patterns cost about 4 µs per order. B creates its strategy, observer and repository objects
  for each order, which is a fixed cost, so the relative cost falls as the cart grows (2.0× → 1.3×).
- Saving one order in the database takes about 2.9 ms, around 700 times more. At that level the
  difference disappears.
- 32 clients: B was ahead in both runs. B does more work, so the code cannot explain this. We
  treat it as noise from running client and server on the same 2-core machine, and will check it
  on a separate client machine in M3.

## 5. Hypotheses: preliminary verdict

| | Verdict | Evidence |
|---|---|---|
| H1 fewer existing lines edited | **Not supported** | 3 vs 4 lines. The real difference is the complexity of the code edited: 120 vs 10. |
| H2 lower complexity, higher maintainability | **Supported** | largest function 33 vs 7; MI 33.8 vs 53.3 (it changes with comments, see section 3) |
| H3 fewer components affected | **Not supported for files** | 9 vs 5 files, but B never edited a function above complexity 6 |
| H4 more code, slower | **Supported** | 2.4× lines of code, 2.7× lines added; 1.3–2× slower logic, not measurable with the database |

## 6. Limitations

- The same team wrote both variants and the change requests. The predictions were committed
  before the changes, and CR5 was chosen as a case against the patterns, but there is still a
  risk of bias.
- One feature and a small code base: results may not generalise to large systems.
- Lines and complexity are proxies for effort. We did not time people making the changes.
- Speed was measured on one 2-core Linux VM, with the load client on the same machine.
- Money is stored as floating-point numbers in both variants, which caused the rounding issue.
- Equivalence uses A as the reference, so every difference shows up as a "B defect".

# Change experiment: protocol (written before the changes were made)

**Question (H1, H3):** when the shop's rules change, how much *existing* code must be edited in
Variant A (one function, no patterns) and in Variant B (Strategy, Factory, Observer, Repository,
Service Layer)?

## The 5 change requests

Each change is a realistic request for an online shop. The same change is made in both variants,
in two separate commits (`[CRn-A]` and `[CRn-B]`), so `git diff` can measure each one alone.

| ID | Type | Change request |
|---|---|---|
| CR1 | New discount (extension) | Code `blackfriday`: 20% off, at most 300 lei. |
| CR2 | New payment method (extension) | Instalments `rate:N`: N = 3, 6 or 12 months, fee 0%, 3% or 6% of the amount after discount. Any other N is an unknown method (treated like cash on delivery, as today). |
| CR3 | New notification (extension) | Push notification to the mobile app after every order: `push: Comanda KERVEN: total X Lei`, sent after the SMS and before the stock updates. |
| CR4 | Rule change (parameters) | Free shipping from 250 lei instead of 200; shipping costs 19.99 lei instead of 15. |
| CR5 | Cross-cutting rule (not planned for) | Orders paid with the KERVEN card always get free shipping. |

## Predictions (stated before measuring)

| ID | Prediction | Why |
|---|---|---|
| CR1–CR3 | B edits fewer existing lines than A | These are exactly the "axes of change" the patterns were built for: add a class, register it. |
| CR4 | No real difference | Both variants keep these numbers in named constants. |
| CR5 | **A edits fewer lines than B** | The rule links payment and shipping. In A it is one more condition in the same function; in B the payment strategy must start to know about shipping, which its interface was not designed for. |

If a prediction fails, we report it as it is.

## What is measured for each change (per variant)

Only the variant's own folder is counted (`fara_sabloane/` or `cu_sabloane/`). Tests and
documentation are not counted.

- **Existing lines edited or deleted**: the `-` lines of `git diff -U0`. These are lines that
  already worked and could be broken (main metric for H1).
- **Lines added.**
- **Files touched** (H3, coupling).
- **Existing functions edited**: functions or methods that had at least one existing line edited
  (H3). Found by matching the edited lines with radon's function boundaries.
- **Growth after the change**: complexity of the largest function, average complexity, lines of
  code (H2, H4).

After every change, both variants must still give identical results on the 4 fixed orders and on
2000 random orders that also use the new codes.

## How to reproduce

```
cd backend
python -m comparison.experiments.measure_changes
```

The script reads the commits from Git, prints the table and writes `comparison/results/changes.json`.

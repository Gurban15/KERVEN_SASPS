# comparison — experimentul SASPS (cu vs fără șabloane)

Compară aceeași funcționalitate de **procesare a comenzii** KERVEN în două
variante, pe măsurători obiective.

## Structură
- `fara_sabloane/monolit.py` — Varianta A: totul într-o funcție, if/elif hardcodat.
- `cu_sabloane/` — Varianta B, cu șabloane:
  - `strategies/discount.py`, `strategies/payment.py` — **Strategy**
  - `factories.py` — **Factory**
  - `observers.py` — **Observer** (email/SMS/stoc)
  - `repositories.py` — **Repository** (acces la date izolat)
  - `services.py` — **Service layer** (orchestrare)
- `scenarios.py` — 4 comenzi fixe: ambele variante dau exact același rezultat.
- `random_orders.py` — 200 000 de comenzi aleatoare prin ambele variante.
- `metrics/run_metrics.py` — CC, MI, LOC (radon).
- `experiments/` — cele 5 schimbări (CR1–CR5): protocolul și măsurarea cu git diff.
- `benchmark.py`, `load_test.py` — viteza (median, p95, 30 de rulări) și testul de încărcare.
- `results/` — rezultatele (JSON) și graficele.

## Rulare
```
python manage.py compare          # echivalență + metrici + experimentul cu schimbări
python manage.py benchmark        # viteză
python -m comparison.load_test    # test de încărcare (serverul pornit)
python -m comparison.scenarios    # doar echivalența
python -m comparison.metrics.run_metrics
```

## Ipoteze verificate
- **H1** — mai puține linii de cod existent modificate la o schimbare (risc de regresie mic).
- **H2** — complexitate ciclomatică mai mică, mentenabilitate (MI) mai mare.
- **H3** — cuplare mai scăzută (logica e separată pe componente mici).

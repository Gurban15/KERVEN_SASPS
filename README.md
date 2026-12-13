# SASPS – Milestone 2 (Week 12)

**Team Members:**
- Choganov Gurban 	MTI2	gurban.choganov@stud.fils.upb.ro	   159057
- Amanova Ogulnyaz 	MTI2	ogulnyaz.amanova@stud.fils.upb.ro	159216

---

# KERVEN – Does good code design really help? A comparison on an online shop

## What is this project?

KERVEN is a small online shop for tech products: phones, laptops, TVs, home appliances and accessories. It works like eMAG or Altex. You can browse products, add them to a cart and place an order. There is also an admin page where products and orders are managed.

We use this shop to answer one question:

> **Is code written with design patterns really easier to change and maintain than "quick and messy" code? And what does it cost?**

To find out, we wrote the same part of the shop – **placing an order** – in two different ways:

- **Version A – "messy" code:** everything is inside one big function, with many `if / elif` checks. This is a common bad habit (an *anti-pattern*).
- **Version B – "organised" code:** the same work is split into small pieces using **design patterns**.

Both versions get the same order and must give exactly the same result. This way, any difference we measure comes only from how the code is written.

We also want to be honest about the downside: organised code usually means **more files and more lines**. We measure that too.

## Our goals

- Explain the design patterns we use, in simple terms.
- Build the order part in two versions that do exactly the same thing.
- Measure both versions with tools, not with opinions.
- Check how much work it takes to add something new (a new discount, a new payment method, a new type of notification).
- Compare speed, alone and with the database, and under load.

## What happens when an order is placed

1. Add up the prices of the products in the cart.
2. Apply a discount, if the customer has a code.
3. Add a payment fee (for example, cash on delivery costs 5 lei more).
4. Add shipping (free above 200 lei, otherwise 15 lei).
5. Save the order and send notifications (email, SMS, stock update).

This same work is written once as Version A and once as Version B.

## The patterns we use (simple explanation)

### Strategy – "one interchangeable piece per option"
Each discount type and each payment method gets its own small class. They all look the same from outside, so they can be swapped easily.
- Discounts: no discount, percentage, fixed amount, bundle (3+ products).
- Payments: card, cash on delivery, KERVEN card.

**In Version A** all of this is one long `if / elif` list inside the big function.

### Factory – "one place that picks the right piece"
A small function gets a text like `"card"` and returns the right payment object. The rest of the code doesn't need to know which classes exist.

**In Version A** this choice is scattered inside the big function.

### Observer – "tell everyone who is interested"
When an order is placed, the order announces it. The email sender, the SMS sender and the stock updater are "listening" and react on their own.

**In Version A** the email, SMS and stock code is written directly inside the price calculation.

### Repository – "one door to the database"
All saving and loading of orders goes through one place. For tests we save in memory; in the real shop we save in PostgreSQL. The order logic doesn't care which one.

### Service Layer – "one manager that runs the steps"
One class (`OrderService`) runs the 5 steps in order and calls the right pieces. It is the only entry point for placing an order.

## What the shop can do

- Home page, categories, product page, search, favourites, cart and checkout.
- Admin page for products, categories, orders and banners (in Romanian, English and Turkmen).
- An API that gives the shop its data: `/api/products/`, `/api/categories/`, `/api/banners/`.
- Placing an order on the checkout page: it is saved in the database through Version A or Version B.
- One command that checks both versions and prints the measurements.

> Payments and notifications are **simulated**. No real money is charged and no real messages are sent.

## Tools we use

- **Python + Django** – the backend (server, admin page, API)
- **PostgreSQL** – the database (SQLite can be used for a quick start)
- **HTML, CSS, JavaScript** – the shop pages
- **radon** – a tool that measures how complex and how maintainable code is
- **Git and GitHub** – to save and share our code

## How we compare the two versions

1. **Same result?** We send 4 test orders through both versions. The final totals must be identical.
2. **How complicated is the code?** The `radon` tool counts files, lines, functions, *complexity* and a *maintainability score*.
3. **How hard is it to add something new?** We really made 5 changes in both versions and measured each one with `git diff`: lines edited, lines added, files touched, and how complex the existing code we had to open was.
4. **How fast is it?** We time both versions 30 times (alone and with the database) and send hundreds of orders at the same time to the server.

**What we expect:** Version B will be simpler per function and easier to change, but it will have more files and more code.

### Two words explained
- **Complexity (cyclomatic complexity):** roughly, how many different paths the code can take (each `if` adds one). Lower is easier to read and test.
- **Maintainability Index:** a score from 0 to 100 for how easy code is to maintain. Higher is better. It also counts comments, so more comments give a higher score.

---

## What we did

**Milestone 1:** built the shop (frontend, backend, admin page, database, API, product photos), wrote Version A and Version B, proved they give the same results, and took the first measurements.

**Milestone 2:**
- The checkout page now **saves the order in the database**, through Version A or Version B (`checkout.html?variant=A`).
- A much stronger same-result check: **200 000 random orders**. It found 2 real bugs in Version B, now fixed.
- **5 real changes** made in both versions (new discount, new payment, new notification, new shipping limits, free shipping for the KERVEN card), each in its own commit, measured with `git diff`.
- **Speed tests**: 30 repeated runs, with and without the database, and a load test with up to 32 clients at the same time.
- Charts and tables of the results.

Full method: [docs/METHODOLOGY.md](docs/METHODOLOGY.md) · Full results: [docs/RESULTS_M2.md](docs/RESULTS_M2.md)

---

## Where things are in the project

| Folder / file | What it is |
| :--- | :--- |
| `frontend/` | The shop pages the customer sees |
| `backend/catalog/` | Products, categories, photos, banners, and the API |
| `backend/orders/` | Orders saved in the database |
| `backend/comparison/fara_sabloane/monolit.py` | **Version A** – the messy version |
| `backend/comparison/cu_sabloane/` | **Version B** – the version with patterns |
| `backend/comparison/scenarios.py` | The 4 test orders that check both versions give the same result |
| `backend/comparison/metrics/run_metrics.py` | Takes the measurements |
| `backend/comparison/random_orders.py` | 200 000 random orders through both versions |
| `backend/comparison/experiments/` | The 5 changes: plan (`CHANGES.md`) and measuring script |
| `backend/comparison/benchmark.py` | Speed test (alone and with the database) |
| `backend/comparison/load_test.py` | Many orders at the same time through the API |
| `backend/comparison/results/` | All results (JSON) and charts |
| `backend/orders/api.py` | `POST /api/orders/` – the checkout sends orders here |
| `docs/` | Method and results of Milestone 2 |

---

## Problems we found in Version A (anti-patterns)

1. **One function does everything ("God function")**
   Prices, discount, payment, shipping, status and notifications are all in one function. It is long and hard to read, with a complexity of **22** in M1, and **33** after the 5 changes of M2.

2. **Long `if / elif` lists**
   To add a new discount (for example, Black Friday) or a new payment method, you have to open the big function and edit it. It's easy to break something that worked before.

3. **Everything is glued together**
   Email and SMS code sits right next to the price calculation. You can't test the discount alone without also running the notifications.

4. **Hidden guesses and hardcoded numbers**
   If the payment method is unknown, the code quietly treats it as cash on delivery. If a discount code is unknown, it is quietly ignored. Numbers like 200 lei, 15 lei and 5 lei are written directly inside the logic.

---

## Results (Milestone 2)

All **200 000 of 200 000** random orders give the same result in both versions.

**The 5 changes:**

| | Version A (messy) | Version B (patterns) |
| :--- | ---: | ---: |
| Existing lines edited (all 5 changes) | 3 | 4 |
| Lines added | 18 | 48 |
| Files touched | 5 | 9 |
| Complexity of the existing code we had to open | **120** | **10** |
| Bugs caused by a change | 0 | 1 |

**The code after the changes:**

| | Version A | Version B |
| :--- | ---: | ---: |
| Complexity of the biggest function | 33 (was 22 in M1) | 7 |
| Lines of code | 82 | 200 |
| Files | 1 | 6 |

**Speed:** Version B is 1.3 to 2 times slower when only the calculation is timed (about 4 microseconds more per order). When the order is also saved in the database, both take about 2.9 ms and the difference is too small to measure. Under load both handle the same number of orders per second.

**In short:** the patterns did **not** reduce the number of edited lines; our Milestone 1 estimate (12 vs 1) was wrong. What they changed is *where* the new code goes. In Version A every new rule goes inside one big function that keeps growing (complexity 22 → 33). In Version B it goes into new small classes, and the old code we touch is simple. The price: 2.5 times more code, and a little more work for a rule that crosses two parts (free shipping for the KERVEN card).

---

## How to run it (Mac / Linux)

You need **Python 3.10+**. PostgreSQL is optional: put `USE_SQLITE=1` in the `.env` file to skip it.

### 1. Backend (first terminal)
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # fill in the database details, or set USE_SQLITE=1
python manage.py migrate        # creates the tables
python manage.py seed           # adds 20 products, categories and banners
python manage.py import_photos --dir product_photos --force   # adds the product photos
python manage.py createsuperuser  # your admin login
python manage.py runserver
```
- Admin page: http://127.0.0.1:8000/admin/
- API: http://127.0.0.1:8000/api/products/

### 2. Shop pages (second terminal)
```bash
cd frontend
python3 -m http.server 5500
```
- Shop: http://localhost:5500

### 3. Run the comparison
```bash
cd backend
source venv/bin/activate
python manage.py migrate                  # once, after updating the code
python manage.py compare                  # same results + metrics + the 5 changes (~10 s)
python manage.py benchmark                # speed (~15 s)
python -m comparison.load_test            # load test, with the server running (~1 min)
python -m comparison.results.make_charts  # charts in comparison/results/charts/
```
Results are saved in `backend/comparison/results/`.

---

## Next steps (until Milestone 3)

- Store money as exact decimals instead of floating-point numbers in both versions (and measure that change too).
- A second person makes 2 new changes in both versions without seeing the first person's work, to reduce our own bias.
- Repeat the speed tests on another computer, with the load-test client on a separate machine.
- Final paper (PDF) structured as a scientific article, and tag `M3`.

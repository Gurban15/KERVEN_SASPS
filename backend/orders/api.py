"""POST /api/orders/ : the checkout page sends the cart here.

Prices are read from the database, never from the browser. The order is then
processed by Variant A (without patterns) or Variant B (with patterns), which
also save it. Variant B is the default; "variant": "A" selects the other one.
Payments are simulated: no money is charged.
"""
import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from catalog.models import Product
from comparison.cu_sabloane import services
from comparison.cu_sabloane.repositories import DjangoOrderRepository
from comparison.fara_sabloane import monolit

MAX_QTY = 99


def _eroare(mesaj, cod=400):
    return JsonResponse({"error": mesaj}, status=cod)


@csrf_exempt
@require_POST
def create_order(request):
    try:
        data = json.loads(request.body or "{}")
    except ValueError:
        return _eroare("invalid JSON")

    cart = data.get("items") or []
    if not cart:
        return _eroare("the cart is empty")

    ids = [c.get("product_id") for c in cart]
    produse = Product.objects.filter(pk__in=ids, is_active=True).in_bulk()
    items = []
    for c in cart:
        p = produse.get(c.get("product_id"))
        try:
            qty = int(c.get("qty", 1))
        except (TypeError, ValueError):
            qty = 0
        if p is None or not 1 <= qty <= MAX_QTY:
            return _eroare("unknown product or wrong quantity: %s" % c)
        items.append({"product_id": p.pk, "name": p.name_ro,
                      "price": p.final_price, "qty": qty})

    client = {
        "name": str(data.get("name", ""))[:160],
        "phone": str(data.get("phone", ""))[:40],
        "address": str(data.get("address", "")),
    }
    discount = data.get("discount_code") or "none"
    payment = data.get("payment_method") or "card"
    variant = "A" if str(data.get("variant", "B")).upper() == "A" else "B"

    if variant == "A":
        rez = monolit.proceseaza_comanda(items, discount, payment, client, salveaza=True)
    else:
        rez = services.proceseaza_comanda(items, discount, payment, client,
                                          repository=DjangoOrderRepository())
    rez["variant"] = variant
    return JsonResponse(rez, status=201)

"""Varianta A: fără șabloane. Toată comanda e procesată într-o singură funcție."""

TRANSPORT_GRATUIT_PESTE = 250.0
TAXA_TRANSPORT = 19.99


def proceseaza_comanda(items, discount_code, payment_method, client=None, salveaza=False):
    # 1. subtotal
    subtotal = 0.0
    for it in items:
        subtotal += float(it["price"]) * int(it["qty"])
    nr_articole = sum(int(it["qty"]) for it in items)

    # 2. reducere
    reducere = 0.0
    if discount_code is None or discount_code == "none" or discount_code == "":
        reducere = 0.0
    elif discount_code.startswith("procent:"):
        try:
            p = float(discount_code.split(":")[1])
        except (IndexError, ValueError):
            p = 0.0
        if p < 0:
            p = 0.0
        if p > 90:
            p = 90.0
        reducere = subtotal * p / 100.0
    elif discount_code.startswith("fix:"):
        try:
            f = float(discount_code.split(":")[1])
        except (IndexError, ValueError):
            f = 0.0
        if f < 0:
            f = 0.0
        if f > subtotal:
            f = subtotal
        reducere = f
    elif discount_code == "bundle":
        # 10% de la 3 articole
        if nr_articole >= 3:
            reducere = subtotal * 0.10
        else:
            reducere = 0.0
    elif discount_code == "blackfriday":
        # 20%, cel mult 300 lei
        reducere = subtotal * 0.20
        if reducere > 300.0:
            reducere = 300.0
    else:
        reducere = 0.0

    dupa_reducere = subtotal - reducere

    # 3. taxa de plată
    taxa_plata = 0.0
    if payment_method == "card":
        taxa_plata = 0.0
    elif payment_method == "ramburs":
        taxa_plata = 5.0
    elif payment_method == "kerven_card":
        # 2% bonus de loialitate
        taxa_plata = -dupa_reducere * 0.02
    elif payment_method == "rate:3":
        taxa_plata = 0.0
    elif payment_method == "rate:6":
        taxa_plata = dupa_reducere * 0.03
    elif payment_method == "rate:12":
        taxa_plata = dupa_reducere * 0.06
    else:
        taxa_plata = 5.0

    # 4. transport
    if dupa_reducere >= TRANSPORT_GRATUIT_PESTE or payment_method == "kerven_card":
        transport = 0.0
    else:
        transport = TAXA_TRANSPORT

    total = dupa_reducere + taxa_plata + transport
    if total < 0:
        total = 0.0

    # 5. status și notificări
    status = "paid"
    notificari = []
    # email
    notificari.append(
        "email: Comanda confirmată, total %.2f Lei" % total
    )
    # sms
    notificari.append(
        "sms: Comanda ta KERVEN a fost plătită (%.2f Lei)" % total
    )
    # push în aplicația mobilă
    notificari.append(
        "push: Comanda KERVEN: total %.2f Lei" % total
    )
    # actualizare stoc
    for it in items:
        notificari.append(
            "stoc: -%d x %s" % (int(it["qty"]), it.get("name", "produs"))
        )

    rezultat = {
        "subtotal": round(subtotal, 2),
        "reducere": round(reducere, 2),
        "taxa_plata": round(taxa_plata, 2),
        "transport": round(transport, 2),
        "total": round(total, 2),
        "status": status,
        "notificari": notificari,
    }

    # 6. salvare direct în baza de date
    if salveaza:
        from orders.models import Order, OrderItem

        client = client or {}
        o = Order.objects.create(
            full_name=client.get("name", ""),
            phone=client.get("phone", ""),
            address=client.get("address", ""),
            status=status,
            payment_method=payment_method or "",
            discount_code=discount_code or "",
            subtotal=rezultat["subtotal"],
            discount=rezultat["reducere"],
            payment_fee=rezultat["taxa_plata"],
            shipping=rezultat["transport"],
            grand_total=rezultat["total"],
            variant="A",
        )
        for it in items:
            OrderItem.objects.create(
                order=o,
                product_id=it.get("product_id"),
                name=it.get("name", ""),
                price=it["price"],
                qty=it["qty"],
            )
        rezultat["order_id"] = o.pk

    return rezultat

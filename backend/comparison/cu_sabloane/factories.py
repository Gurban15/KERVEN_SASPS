"""Factory: alege strategia potrivită după cod."""
from .strategies.discount import (
    DiscountStrategy,
    FaraReducere,
    ReducereProcent,
    ReducereFixa,
    ReducereBundle,
    ReducereBlackFriday,
)
from .strategies.payment import (
    PaymentStrategy,
    PlataCard,
    PlataRamburs,
    PlataKervenCard,
)


def _valoare(cod: str) -> float:
    # a malformed value counts as 0, as in variant A
    try:
        return float(cod.split(":")[1])
    except (IndexError, ValueError):
        return 0.0


def creeaza_reducere(cod: str) -> DiscountStrategy:
    if not cod or cod == "none":
        return FaraReducere()
    if cod.startswith("procent:"):
        return ReducereProcent(_valoare(cod))
    if cod.startswith("fix:"):
        return ReducereFixa(_valoare(cod))
    if cod == "bundle":
        return ReducereBundle()
    if cod == "blackfriday":
        return ReducereBlackFriday()
    return FaraReducere()


_METODE = {
    "card": PlataCard,
    "ramburs": PlataRamburs,
    "kerven_card": PlataKervenCard,
}


def creeaza_plata(metoda: str) -> PaymentStrategy:
    clasa = _METODE.get(metoda, PlataRamburs)
    return clasa()

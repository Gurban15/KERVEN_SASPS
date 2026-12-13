"""Strategy pentru metodele de plată."""
from abc import ABC, abstractmethod


class PaymentStrategy(ABC):
    @abstractmethod
    def taxa(self, suma: float) -> float:
        raise NotImplementedError

    @property
    @abstractmethod
    def eticheta(self) -> str:
        raise NotImplementedError

    def transport_gratuit(self) -> bool:
        return False


class PlataCard(PaymentStrategy):
    eticheta = "Card bancar"

    def taxa(self, suma):
        return 0.0


class PlataRamburs(PaymentStrategy):
    eticheta = "Ramburs (la livrare)"

    def __init__(self, taxa_fixa: float = 5.0):
        self.taxa_fixa = taxa_fixa

    def taxa(self, suma):
        return self.taxa_fixa


class PlataKervenCard(PaymentStrategy):
    eticheta = "Card KERVEN"

    def __init__(self, bonus_procent: float = 2.0):
        self.bonus_procent = bonus_procent

    def taxa(self, suma):
        # bonus de loialitate
        return -suma * self.bonus_procent / 100.0

    def transport_gratuit(self):
        return True


class PlataRate(PaymentStrategy):
    DOBANZI = {3: 0.0, 6: 3.0, 12: 6.0}

    def __init__(self, luni: int):
        self.luni = luni

    @property
    def eticheta(self):
        return "Rate %d luni" % self.luni

    def taxa(self, suma):
        # same order of operations as variant A, so rounding is identical
        return suma * (self.DOBANZI[self.luni] / 100.0)

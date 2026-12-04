from abc import ABC, abstractmethod
from datetime import date, timedelta

from app.models.excecoes import DadoInvalidoErro


class Plano(ABC):
    """Topo da hierarquia. Não existe plano genérico: só planos concretos."""

    NOME = ""
    PRECO_CESTA = 0.0  # valor padrão de cada cesta, definido em cada filha

    def __init__(self, preco_cesta: float | None = None):
        self._preco_cesta = 0.0
        self.preco_cesta = self.PRECO_CESTA if preco_cesta is None else preco_cesta

    @property
    def nome(self) -> str:
        return self.NOME

    @property
    def preco_cesta(self) -> float:
        return self._preco_cesta

    @preco_cesta.setter
    def preco_cesta(self, valor: float):
        if isinstance(valor, bool) or not isinstance(valor, (int, float)) or valor <= 0:
            raise DadoInvalidoErro("O preço da cesta deve ser maior que zero")
        self._preco_cesta = float(valor)

    @abstractmethod
    def valor_mensal(self) -> float:
        """Quanto o assinante paga por mês neste plano."""

    @abstractmethod
    def proxima_entrega(self, base: date) -> date:
        """Data da entrega seguinte à data base."""


class Semanal(Plano):
    NOME = "semanal"
    PRECO_CESTA = 40.0
    ENTREGAS_POR_MES = 4
    INTERVALO_DIAS = 7

    def __init__(self, preco_cesta: float | None = None):
        super().__init__(preco_cesta)

    def valor_mensal(self) -> float:
        return self.ENTREGAS_POR_MES * self.preco_cesta

    def proxima_entrega(self, base: date) -> date:
        return base + timedelta(days=self.INTERVALO_DIAS)


class Quinzenal(Plano):
    NOME = "quinzenal"
    PRECO_CESTA = 45.0
    ENTREGAS_POR_MES = 2
    INTERVALO_DIAS = 14

    def __init__(self, preco_cesta: float | None = None):
        super().__init__(preco_cesta)

    def valor_mensal(self) -> float:
        return self.ENTREGAS_POR_MES * self.preco_cesta

    def proxima_entrega(self, base: date) -> date:
        return base + timedelta(days=self.INTERVALO_DIAS)


class Mensal(Plano):
    NOME = "mensal"
    PRECO_CESTA = 55.0
    ENTREGAS_POR_MES = 1
    INTERVALO_DIAS = 30

    def __init__(self, preco_cesta: float | None = None):
        super().__init__(preco_cesta)

    def valor_mensal(self) -> float:
        return self.ENTREGAS_POR_MES * self.preco_cesta

    def proxima_entrega(self, base: date) -> date:
        return base + timedelta(days=self.INTERVALO_DIAS)


# Registro nome -> classe: evita qualquer "if nome == ..." ao recriar o plano.
PLANOS: dict[str, type[Plano]] = {
    Semanal.NOME: Semanal,
    Quinzenal.NOME: Quinzenal,
    Mensal.NOME: Mensal,
}


def criar_plano(nome: str) -> Plano:
    classe = PLANOS.get(str(nome).strip().lower())
    if classe is None:
        validos = ", ".join(PLANOS)
        raise DadoInvalidoErro(f"Plano desconhecido: {nome!r}. Use um de: {validos}")
    return classe()

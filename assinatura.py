from datetime import date

from app.models.assinante import Assinante
from app.models.excecoes import ConflitoErro, DadoInvalidoErro
from app.models.plano import Plano, criar_plano

ATIVA, PAUSADA, CANCELADA = "ativa", "pausada", "cancelada"
STATUS_VALIDOS = (ATIVA, PAUSADA, CANCELADA)


class Assinatura:
    """Composição: guarda um Plano e um Assinante e usa os dois nos seus métodos."""

    MAX_PAUSAS = 2

    def __init__(
        self,
        plano: Plano,
        assinante: Assinante,
        data_inicio: date | None = None,
        id: int | None = None,
        status: str = ATIVA,
        pausas: int = 0,
    ):
        if not isinstance(plano, Plano):
            raise DadoInvalidoErro("A assinatura exige um plano válido")
        if not isinstance(assinante, Assinante):
            raise DadoInvalidoErro("A assinatura exige um assinante válido")
        if status not in STATUS_VALIDOS:
            raise DadoInvalidoErro(f"Status inválido: {status!r}")
        if pausas < 0 or pausas > self.MAX_PAUSAS:
            raise DadoInvalidoErro("Quantidade de pausas inválida")
        self._id = id
        self._plano = plano
        self._assinante = assinante
        self._data_inicio = data_inicio or date.today()
        self._status = status
        self._pausas = pausas

    # ---- leitura (atributos protegidos, sem setter direto) ----
    @property
    def id(self) -> int | None:
        return self._id

    @property
    def plano(self) -> Plano:
        return self._plano

    @property
    def assinante(self) -> Assinante:
        return self._assinante

    @property
    def data_inicio(self) -> date:
        return self._data_inicio

    @property
    def status(self) -> str:
        return self._status

    @property
    def pausas(self) -> int:
        return self._pausas

    # ---- regras ----
    def pausar(self):
        if self._status == CANCELADA:
            raise ConflitoErro("Assinatura cancelada não pode ser pausada")
        if self._status == PAUSADA:
            raise ConflitoErro("Assinatura já está pausada")
        if self._pausas >= self.MAX_PAUSAS:
            raise ConflitoErro(f"Limite de {self.MAX_PAUSAS} pausas atingido")
        self._pausas += 1
        self._status = PAUSADA

    def retomar(self):
        if self._status != PAUSADA:
            raise ConflitoErro("Só é possível retomar uma assinatura pausada")
        self._status = ATIVA

    def cancelar(self):
        if self._status == CANCELADA:
            raise ConflitoErro("Assinatura já está cancelada")
        self._status = CANCELADA

    def trocar_plano(self, novo_plano: Plano):
        if self._status == CANCELADA:
            raise ConflitoErro("Assinatura cancelada não pode trocar de plano")
        if not isinstance(novo_plano, Plano):
            raise DadoInvalidoErro("A assinatura exige um plano válido")
        self._plano = novo_plano

    def valor_mensal(self) -> float:
        return self._plano.valor_mensal()

    def proximas_entregas(self, quantidade: int = 3, hoje: date | None = None) -> list[date]:
        """Próximas datas de entrega a partir de hoje, segundo o plano."""
        if self._status == CANCELADA:
            raise ConflitoErro("Assinatura cancelada não recebe entrega")
        if self._status == PAUSADA:
            raise ConflitoErro("Assinatura pausada não gera entregas")
        if quantidade < 1:
            raise DadoInvalidoErro("A quantidade de entregas deve ser pelo menos 1")
        referencia = hoje or date.today()
        datas: list[date] = []
        atual = self._data_inicio
        while len(datas) < quantidade:
            atual = self._plano.proxima_entrega(atual)
            if atual >= referencia:
                datas.append(atual)
        return datas

    # ---- conversão ----
    def to_dict(self) -> dict:
        """Formato salvo no JSON (guarda só o id do assinante e o nome do plano)."""
        return {
            "id": self._id,
            "assinante_id": self._assinante.id,
            "plano": self._plano.nome,
            "data_inicio": self._data_inicio.isoformat(),
            "status": self._status,
            "pausas": self._pausas,
        }

    def resumo(self) -> dict:
        """Formato devolvido pela API."""
        dados = self.to_dict()
        dados["valor_mensal"] = self.valor_mensal()
        return dados

    @classmethod
    def from_dict(cls, dados: dict, assinante: Assinante) -> "Assinatura":
        return cls(
            plano=criar_plano(dados["plano"]),
            assinante=assinante,
            data_inicio=date.fromisoformat(dados["data_inicio"]),
            id=dados.get("id"),
            status=dados.get("status", ATIVA),
            pausas=dados.get("pausas", 0),
        )

from datetime import date

from app.data.repositorio import Repositorio
from app.models.assinante import Assinante
from app.models.assinatura import ATIVA, Assinatura
from app.models.excecoes import ConflitoErro, DadoInvalidoErro, NaoEncontradoErro
from app.models.plano import criar_plano


class AssinaturaController:
    def __init__(self, repo_assinaturas: Repositorio, repo_assinantes: Repositorio):
        self._repo = repo_assinaturas
        self._repo_assinantes = repo_assinantes

    # ---- apoio: reconstrói objetos a partir do JSON ----
    def _assinante(self, assinante_id: int) -> Assinante:
        dados = self._repo_assinantes.buscar(assinante_id)
        if dados is None:
            raise NaoEncontradoErro(f"Assinante {assinante_id} não encontrado")
        return Assinante.from_dict(dados)

    def _montar(self, dados: dict) -> Assinatura:
        return Assinatura.from_dict(dados, self._assinante(dados["assinante_id"]))

    def _obter(self, id: int) -> Assinatura:
        dados = self._repo.buscar(id)
        if dados is None:
            raise NaoEncontradoErro(f"Assinatura {id} não encontrada")
        return self._montar(dados)

    # ---- casos de uso ----
    def listar(self, plano: str | None = None, status: str | None = None) -> list[dict]:
        assinaturas = [self._montar(d) for d in self._repo.listar()]
        if plano:
            assinaturas = [a for a in assinaturas if a.plano.nome == plano.lower()]
        if status:
            assinaturas = [a for a in assinaturas if a.status == status.lower()]
        return [a.resumo() for a in assinaturas]

    def buscar(self, id: int) -> dict:
        return self._obter(id).resumo()

    def criar(self, assinante_id: int, plano: str, data_inicio: date | None) -> dict:
        assinante = self._assinante(assinante_id)
        assinatura = Assinatura(criar_plano(plano), assinante, data_inicio)
        salvo = self._repo.salvar(assinatura.to_dict())
        return self._obter(salvo["id"]).resumo()

    def trocar_plano(self, id: int, plano: str) -> dict:
        assinatura = self._obter(id)
        assinatura.trocar_plano(criar_plano(plano))
        self._repo.salvar(assinatura.to_dict())
        return assinatura.resumo()

    def alterar_status(self, id: int, status: str) -> dict:
        assinatura = self._obter(id)
        acoes = {
            "pausada": assinatura.pausar,
            "ativa": assinatura.retomar,
            "cancelada": assinatura.cancelar,
        }
        acao = acoes.get(status)
        if acao is None:
            raise DadoInvalidoErro(f"Status inválido: {status!r}")
        acao()
        self._repo.salvar(assinatura.to_dict())
        return assinatura.resumo()

    def remover(self, id: int) -> None:
        if not self._repo.remover(id):
            raise NaoEncontradoErro(f"Assinatura {id} não encontrada")

    def proximas_entregas(
        self, assinante_id: int, quantidade: int = 3, hoje: date | None = None
    ) -> dict:
        """Rota de cálculo: próximas entregas de um assinante.

        Considera só as assinaturas ativas (cancelada e pausada não recebem).
        Se não houver nenhuma ativa, é conflito.
        """
        assinante = self._assinante(assinante_id)
        ativas = [
            a
            for a in (self._montar(d) for d in self._repo.listar() if d["assinante_id"] == assinante_id)
            if a.status == ATIVA
        ]
        if not ativas:
            raise ConflitoErro("O assinante não possui assinatura ativa para receber entregas")
        return {
            "assinante": assinante.nome,
            "entregas": [
                {
                    "assinatura_id": a.id,
                    "plano": a.plano.nome,
                    "datas": [d.isoformat() for d in a.proximas_entregas(quantidade, hoje)],
                }
                for a in ativas
            ],
        }

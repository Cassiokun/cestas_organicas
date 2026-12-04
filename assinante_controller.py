from app.data.repositorio import Repositorio
from app.models.assinante import Assinante
from app.models.excecoes import ConflitoErro, NaoEncontradoErro


class AssinanteController:
    def __init__(self, repo_assinantes: Repositorio):
        self._repo = repo_assinantes

    def listar(self) -> list[dict]:
        return self._repo.listar()

    def buscar(self, id: int) -> dict:
        dados = self._repo.buscar(id)
        if dados is None:
            raise NaoEncontradoErro(f"Assinante {id} não encontrado")
        return dados

    def criar(self, nome: str, email: str) -> dict:
        assinante = Assinante(nome, email)  # o model valida nome e e-mail
        if any(a["email"] == assinante.email for a in self._repo.listar()):
            raise ConflitoErro(f"Já existe um assinante com o e-mail {assinante.email}")
        return self._repo.salvar(assinante.to_dict())

"""Ponto único que decide quais arquivos JSON os controllers usam."""
from pathlib import Path

from app.controllers.assinante_controller import AssinanteController
from app.controllers.assinatura_controller import AssinaturaController
from app.data.repositorio import RepositorioJson

PASTA_DADOS = Path(__file__).parent / "data"


def _repo_assinantes() -> RepositorioJson:
    return RepositorioJson(PASTA_DADOS / "assinantes.json")


def _repo_assinaturas() -> RepositorioJson:
    return RepositorioJson(PASTA_DADOS / "assinaturas.json")


def get_assinante_controller() -> AssinanteController:
    return AssinanteController(_repo_assinantes())


def get_assinatura_controller() -> AssinaturaController:
    return AssinaturaController(_repo_assinaturas(), _repo_assinantes())

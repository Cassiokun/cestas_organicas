from app.data.repositorio import Repositorio, RepositorioJson

import pytest


def test_repositorio_abstrato_nao_instancia():
    with pytest.raises(TypeError):
        Repositorio()


def test_repositorio_json_persiste(tmp_path):
    arquivo = tmp_path / "dados.json"
    repo = RepositorioJson(arquivo)
    salvo = repo.salvar({"id": None, "nome": "Maria"})
    assert salvo["id"] == 1

    # "reiniciar o servidor": um repositório novo lendo o mesmo arquivo
    outro = RepositorioJson(arquivo)
    assert outro.buscar(1)["nome"] == "Maria"


def test_repositorio_json_atualiza_e_remove(tmp_path):
    repo = RepositorioJson(tmp_path / "dados.json")
    repo.salvar({"id": None, "nome": "A"})
    repo.salvar({"id": None, "nome": "B"})
    repo.salvar({"id": 1, "nome": "A2"})
    assert repo.buscar(1)["nome"] == "A2"
    assert len(repo.listar()) == 2
    assert repo.remover(2) is True
    assert repo.remover(2) is False
    assert repo.buscar(2) is None

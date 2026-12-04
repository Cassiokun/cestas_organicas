from datetime import date

import pytest

from app.controllers.assinante_controller import AssinanteController
from app.controllers.assinatura_controller import AssinaturaController
from app.data.repositorio import RepositorioJson
from app.models.excecoes import ConflitoErro, DadoInvalidoErro, NaoEncontradoErro


def montar(tmp_path):
    repo_assinantes = RepositorioJson(tmp_path / "assinantes.json")
    repo_assinaturas = RepositorioJson(tmp_path / "assinaturas.json")
    return (
        AssinanteController(repo_assinantes),
        AssinaturaController(repo_assinaturas, repo_assinantes),
    )


def test_buscar_inexistente_gera_404(tmp_path):
    assinantes, assinaturas = montar(tmp_path)
    with pytest.raises(NaoEncontradoErro):
        assinantes.buscar(99)
    with pytest.raises(NaoEncontradoErro):
        assinaturas.buscar(99)
    with pytest.raises(NaoEncontradoErro):
        assinaturas.remover(99)


def test_email_duplicado_gera_409(tmp_path):
    assinantes, _ = montar(tmp_path)
    assinantes.criar("Maria", "maria@email.com")
    with pytest.raises(ConflitoErro):
        assinantes.criar("Outra Maria", "MARIA@email.com")


def test_dados_invalidos_geram_422(tmp_path):
    assinantes, assinaturas = montar(tmp_path)
    with pytest.raises(DadoInvalidoErro):
        assinantes.criar("Maria", "invalido")
    assinantes.criar("Maria", "maria@email.com")
    with pytest.raises(DadoInvalidoErro):
        assinaturas.criar(1, "anual", None)


def test_assinatura_de_assinante_inexistente_gera_404(tmp_path):
    _, assinaturas = montar(tmp_path)
    with pytest.raises(NaoEncontradoErro):
        assinaturas.criar(42, "semanal", None)


def test_terceira_pausa_gera_409_e_persiste(tmp_path):
    assinantes, assinaturas = montar(tmp_path)
    assinantes.criar("Maria", "maria@email.com")
    assinaturas.criar(1, "semanal", date(2026, 12, 1))
    for _ in range(2):
        assinaturas.alterar_status(1, "pausada")
        assinaturas.alterar_status(1, "ativa")
    with pytest.raises(ConflitoErro):
        assinaturas.alterar_status(1, "pausada")

    # novo controller sobre os mesmos arquivos: os dados continuam lá
    _, depois = montar(tmp_path)
    assert depois.buscar(1)["pausas"] == 2


def test_trocar_plano_altera_valor_mensal(tmp_path):
    assinantes, assinaturas = montar(tmp_path)
    assinantes.criar("Maria", "maria@email.com")
    assert assinaturas.criar(1, "semanal", None)["valor_mensal"] == 160.0
    assert assinaturas.trocar_plano(1, "mensal")["valor_mensal"] == 55.0


def test_listar_com_filtro_por_plano(tmp_path):
    assinantes, assinaturas = montar(tmp_path)
    assinantes.criar("Maria", "maria@email.com")
    assinaturas.criar(1, "semanal", None)
    assinaturas.criar(1, "mensal", None)
    assert len(assinaturas.listar()) == 2
    assert [a["plano"] for a in assinaturas.listar(plano="mensal")] == ["mensal"]


def test_rota_de_calculo_considera_so_ativas(tmp_path):
    assinantes, assinaturas = montar(tmp_path)
    assinantes.criar("Maria", "maria@email.com")
    assinaturas.criar(1, "semanal", date(2026, 12, 1))
    assinaturas.criar(1, "mensal", date(2026, 12, 1))
    assinaturas.alterar_status(2, "cancelada")

    resultado = assinaturas.proximas_entregas(1, 2, hoje=date(2026, 12, 4))
    assert resultado["assinante"] == "Maria"
    assert len(resultado["entregas"]) == 1  # a cancelada ficou de fora
    assert resultado["entregas"][0]["plano"] == "semanal"
    assert resultado["entregas"][0]["datas"] == ["2026-12-08", "2026-12-15"]


def test_calculo_sem_assinatura_ativa_gera_409(tmp_path):
    assinantes, assinaturas = montar(tmp_path)
    assinantes.criar("Maria", "maria@email.com")
    with pytest.raises(ConflitoErro):
        assinaturas.proximas_entregas(1, 3)
    with pytest.raises(NaoEncontradoErro):
        assinaturas.proximas_entregas(99, 3)

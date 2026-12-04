from datetime import date

import pytest

from app.models.assinante import Assinante
from app.models.assinatura import Assinatura
from app.models.excecoes import ConflitoErro, DadoInvalidoErro
from app.models.plano import Mensal, Plano, Quinzenal, Semanal, criar_plano


def nova_assinatura(plano=None, inicio=date(2026, 12, 1)):
    return Assinatura(plano or Semanal(), Assinante("Maria Silva", "maria@email.com", 1), inicio)


# ---- classe abstrata (requisito 1) ----
def test_plano_nao_pode_ser_instanciado():
    with pytest.raises(TypeError):
        Plano()


def test_filhas_sao_planos():
    for classe in (Semanal, Quinzenal, Mensal):
        assert isinstance(classe(), Plano)


# ---- RN01: valor mensal polimórfico ----
def test_valor_mensal_semanal():
    assert Semanal().valor_mensal() == 160.0


def test_valor_mensal_quinzenal():
    assert Quinzenal().valor_mensal() == 90.0


def test_valor_mensal_mensal():
    assert Mensal().valor_mensal() == 55.0


# ---- RN02: próxima entrega polimórfica ----
def test_proxima_entrega_por_plano():
    base = date(2026, 12, 1)
    assert Semanal().proxima_entrega(base) == date(2026, 12, 8)
    assert Quinzenal().proxima_entrega(base) == date(2026, 12, 15)
    assert Mensal().proxima_entrega(base) == date(2026, 12, 31)


# ---- RN03: no máximo duas pausas ----
def test_terceira_pausa_gera_conflito():
    a = nova_assinatura()
    a.pausar()
    a.retomar()
    a.pausar()
    a.retomar()
    assert a.pausas == 2
    with pytest.raises(ConflitoErro):
        a.pausar()


# ---- RN04: cancelada não recebe entrega ----
def test_cancelada_nao_recebe_entrega():
    a = nova_assinatura()
    a.cancelar()
    with pytest.raises(ConflitoErro):
        a.proximas_entregas(3, hoje=date(2026, 12, 1))


def test_cancelada_nao_pode_ser_pausada_nem_trocar_plano():
    a = nova_assinatura()
    a.cancelar()
    with pytest.raises(ConflitoErro):
        a.pausar()
    with pytest.raises(ConflitoErro):
        a.trocar_plano(Mensal())


# ---- RN05: pausada não gera entregas ----
def test_pausada_nao_gera_entregas():
    a = nova_assinatura()
    a.pausar()
    with pytest.raises(ConflitoErro):
        a.proximas_entregas(3, hoje=date(2026, 12, 1))


def test_proximas_entregas_a_partir_de_hoje():
    a = nova_assinatura(Quinzenal(), inicio=date(2026, 1, 1))
    datas = a.proximas_entregas(2, hoje=date(2026, 12, 4))
    assert len(datas) == 2
    assert all(d >= date(2026, 12, 4) for d in datas)
    assert (datas[1] - datas[0]).days == 14


# ---- RN06: encapsulamento e validação ----
def test_assinante_email_invalido():
    with pytest.raises(DadoInvalidoErro):
        Assinante("Maria", "sem-arroba")


def test_assinante_nome_vazio():
    with pytest.raises(DadoInvalidoErro):
        Assinante("   ", "maria@email.com")


def test_preco_negativo_rejeitado():
    with pytest.raises(DadoInvalidoErro):
        Semanal(preco_cesta=-5)
    plano = Semanal()
    with pytest.raises(DadoInvalidoErro):
        plano.preco_cesta = 0


# ---- RN07: assinatura exige plano e assinante válidos ----
def test_assinatura_exige_plano_e_assinante():
    with pytest.raises(DadoInvalidoErro):
        Assinatura("semanal", Assinante("Ana", "ana@email.com"))
    with pytest.raises(DadoInvalidoErro):
        Assinatura(Semanal(), None)


def test_criar_plano_desconhecido():
    with pytest.raises(DadoInvalidoErro):
        criar_plano("anual")
    assert isinstance(criar_plano("Quinzenal"), Quinzenal)

"""Confere a camada de rotas sem precisar de servidor nem de httpx."""
import asyncio

from main import app
from app.models.excecoes import (
    ConflitoErro,
    DadoInvalidoErro,
    ErroNegocio,
    NaoEncontradoErro,
)


def codigo_para(excecao: ErroNegocio) -> int:
    tratador = app.exception_handlers[type(excecao)]
    resposta = asyncio.run(tratador(None, excecao))
    return resposta.status_code


def test_excecoes_viram_codigos_http_certos():
    assert codigo_para(NaoEncontradoErro("x")) == 404
    assert codigo_para(ConflitoErro("x")) == 409
    assert codigo_para(DadoInvalidoErro("x")) == 422
    assert codigo_para(ErroNegocio("x")) == 400  # nunca 500


def test_quantidade_de_rotas_da_api():
    rotas = [
        r for r in app.routes
        if getattr(r, "methods", None) and r.path not in ("/openapi.json", "/docs", "/redoc", "/docs/oauth2-redirect")
    ]
    total = sum(len(r.methods - {"HEAD", "OPTIONS"}) for r in rotas)
    assert 8 <= total <= 10

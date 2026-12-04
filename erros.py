"""Tradução das exceções de negócio em códigos HTTP. Nada termina em 500."""
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.models.excecoes import (
    ConflitoErro,
    DadoInvalidoErro,
    ErroNegocio,
    NaoEncontradoErro,
)

CODIGOS = {
    NaoEncontradoErro: 404,
    ConflitoErro: 409,
    DadoInvalidoErro: 422,
}


def criar_tratador(codigo: int):
    async def tratador(request, exc: ErroNegocio):
        return JSONResponse(status_code=codigo, content={"detail": exc.mensagem})

    return tratador


def registrar_tratadores(app: FastAPI):
    for classe, codigo in CODIGOS.items():
        app.add_exception_handler(classe, criar_tratador(codigo))
    # Erro de negócio sem filha específica: pedido inválido, nunca 500.
    app.add_exception_handler(ErroNegocio, criar_tratador(400))

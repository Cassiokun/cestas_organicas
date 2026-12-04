"""Exceções de negócio. A camada de rotas traduz cada uma em um código HTTP."""


class ErroNegocio(Exception):
    """Base de todo erro de regra de negócio."""

    def __init__(self, mensagem: str):
        super().__init__(mensagem)
        self.mensagem = mensagem


class NaoEncontradoErro(ErroNegocio):
    """Registro inexistente (HTTP 404)."""


class ConflitoErro(ErroNegocio):
    """Operação incompatível com o estado atual (HTTP 409)."""


class DadoInvalidoErro(ErroNegocio):
    """Dado que viola uma regra do domínio (HTTP 422)."""

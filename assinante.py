import re

from app.models.excecoes import DadoInvalidoErro

_PADRAO_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class Assinante:
    def __init__(self, nome: str, email: str, id: int | None = None):
        self._id = id
        self._nome = ""
        self._email = ""
        self.nome = nome
        self.email = email

    @property
    def id(self) -> int | None:
        return self._id

    @property
    def nome(self) -> str:
        return self._nome

    @nome.setter
    def nome(self, valor: str):
        if not isinstance(valor, str) or not valor.strip():
            raise DadoInvalidoErro("O nome do assinante não pode ser vazio")
        self._nome = valor.strip()

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, valor: str):
        if not isinstance(valor, str) or not _PADRAO_EMAIL.match(valor.strip()):
            raise DadoInvalidoErro("E-mail em formato inválido")
        self._email = valor.strip().lower()

    def to_dict(self) -> dict:
        return {"id": self._id, "nome": self._nome, "email": self._email}

    @classmethod
    def from_dict(cls, dados: dict) -> "Assinante":
        return cls(dados["nome"], dados["email"], dados.get("id"))

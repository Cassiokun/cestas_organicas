import json
import os
from abc import ABC, abstractmethod
from pathlib import Path


class Repositorio(ABC):
    """Contrato de persistência. Trabalha com dicionários, não com regras."""

    @abstractmethod
    def listar(self) -> list[dict]: ...

    @abstractmethod
    def buscar(self, id: int) -> dict | None: ...

    @abstractmethod
    def salvar(self, item: dict) -> dict:
        """Cria (id None) ou atualiza (id existente) e devolve o item salvo."""

    @abstractmethod
    def remover(self, id: int) -> bool: ...


class RepositorioJson(Repositorio):
    def __init__(self, caminho: str | Path):
        self._caminho = Path(caminho)
        if not self._caminho.exists():
            self._caminho.parent.mkdir(parents=True, exist_ok=True)
            self._gravar([])

    def _ler(self) -> list[dict]:
        texto = self._caminho.read_text(encoding="utf-8").strip()
        return json.loads(texto) if texto else []

    def _gravar(self, itens: list[dict]):
        temporario = self._caminho.with_suffix(self._caminho.suffix + ".tmp")
        temporario.write_text(
            json.dumps(itens, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        os.replace(temporario, self._caminho)

    def listar(self) -> list[dict]:
        return self._ler()

    def buscar(self, id: int) -> dict | None:
        return next((i for i in self._ler() if i["id"] == id), None)

    def salvar(self, item: dict) -> dict:
        itens = self._ler()
        if item.get("id") is None:
            item = {**item, "id": max((i["id"] for i in itens), default=0) + 1}
            itens.append(item)
        else:
            posicao = next((n for n, i in enumerate(itens) if i["id"] == item["id"]), None)
            if posicao is None:
                itens.append(item)
            else:
                itens[posicao] = item
        self._gravar(itens)
        return item

    def remover(self, id: int) -> bool:
        itens = self._ler()
        restantes = [i for i in itens if i["id"] != id]
        if len(restantes) == len(itens):
            return False
        self._gravar(restantes)
        return True

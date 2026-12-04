"""Schemas do Pydantic: validam só o FORMATO. As regras ficam nos models."""
from datetime import date
from typing import Literal

from pydantic import BaseModel


class AssinanteIn(BaseModel):
    nome: str
    email: str


class AssinanteOut(BaseModel):
    id: int
    nome: str
    email: str


class AssinaturaIn(BaseModel):
    assinante_id: int
    plano: str
    data_inicio: date | None = None


class PlanoIn(BaseModel):
    plano: str


class StatusIn(BaseModel):
    status: Literal["ativa", "pausada", "cancelada"]


class AssinaturaOut(BaseModel):
    id: int
    assinante_id: int
    plano: str
    data_inicio: date
    status: str
    pausas: int
    valor_mensal: float


class EntregasPlanoOut(BaseModel):
    assinatura_id: int
    plano: str
    datas: list[date]


class ProximasEntregasOut(BaseModel):
    assinante: str
    entregas: list[EntregasPlanoOut]

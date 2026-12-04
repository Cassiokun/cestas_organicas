from fastapi import APIRouter, Depends, Query

from app.controllers.assinante_controller import AssinanteController
from app.controllers.assinatura_controller import AssinaturaController
from app.dependencias import get_assinante_controller, get_assinatura_controller
from app.routes.schemas import (
    AssinanteIn,
    AssinanteOut,
    ProximasEntregasOut,
)

router = APIRouter(prefix="/assinantes", tags=["Assinantes"])


@router.get("", response_model=list[AssinanteOut])
def listar_assinantes(controller: AssinanteController = Depends(get_assinante_controller)):
    return controller.listar()


@router.get("/{assinante_id}", response_model=AssinanteOut)
def buscar_assinante(
    assinante_id: int, controller: AssinanteController = Depends(get_assinante_controller)
):
    return controller.buscar(assinante_id)


@router.post("", response_model=AssinanteOut, status_code=201)
def criar_assinante(
    dados: AssinanteIn, controller: AssinanteController = Depends(get_assinante_controller)
):
    return controller.criar(dados.nome, dados.email)


@router.get("/{assinante_id}/proximas-entregas", response_model=ProximasEntregasOut)
def proximas_entregas(
    assinante_id: int,
    quantidade: int = Query(3, ge=1, le=12),
    controller: AssinaturaController = Depends(get_assinatura_controller),
):
    return controller.proximas_entregas(assinante_id, quantidade)

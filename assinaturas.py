from fastapi import APIRouter, Depends, Response

from app.controllers.assinatura_controller import AssinaturaController
from app.dependencias import get_assinatura_controller
from app.routes.schemas import AssinaturaIn, AssinaturaOut, PlanoIn, StatusIn

router = APIRouter(prefix="/assinaturas", tags=["Assinaturas"])


@router.get("", response_model=list[AssinaturaOut])
def listar_assinaturas(
    plano: str | None = None,
    status: str | None = None,
    controller: AssinaturaController = Depends(get_assinatura_controller),
):
    return controller.listar(plano, status)


@router.get("/{assinatura_id}", response_model=AssinaturaOut)
def buscar_assinatura(
    assinatura_id: int, controller: AssinaturaController = Depends(get_assinatura_controller)
):
    return controller.buscar(assinatura_id)


@router.post("", response_model=AssinaturaOut, status_code=201)
def criar_assinatura(
    dados: AssinaturaIn, controller: AssinaturaController = Depends(get_assinatura_controller)
):
    return controller.criar(dados.assinante_id, dados.plano, dados.data_inicio)


@router.put("/{assinatura_id}", response_model=AssinaturaOut)
def trocar_plano(
    assinatura_id: int,
    dados: PlanoIn,
    controller: AssinaturaController = Depends(get_assinatura_controller),
):
    return controller.trocar_plano(assinatura_id, dados.plano)


@router.patch("/{assinatura_id}/status", response_model=AssinaturaOut)
def alterar_status(
    assinatura_id: int,
    dados: StatusIn,
    controller: AssinaturaController = Depends(get_assinatura_controller),
):
    return controller.alterar_status(assinatura_id, dados.status)


@router.delete("/{assinatura_id}", status_code=204)
def remover_assinatura(
    assinatura_id: int, controller: AssinaturaController = Depends(get_assinatura_controller)
):
    controller.remover(assinatura_id)
    return Response(status_code=204)

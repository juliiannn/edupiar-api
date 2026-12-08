from typing import List, Optional

from fastapi import APIRouter, Depends

from app.config.jwt_authentication import Access, require_permission
from app.dto.request.piar import (CreatePiarAdjustmentRequest, CreatePiarGoalRequest, CreatePiarRequest,
                                  SavePiarProgressRequest, UpdatePiarRequest)
from app.dto.response.api_response import ApiResponse
from app.dto.response.piar import PiarAdjustmentResponse, PiarGoalResponse, PiarProgressResponse, PiarResponse
from app.service.piar_service import PiarService

router = APIRouter(prefix="/piars", tags=["6. PIAR"])

MODULE = "PIAR"
STUDENT_MODULE = "Mi PIAR"


# ===== Plan =====

@router.get("", response_model=ApiResponse[List[PiarResponse]])
def get_piars(
    school_year: Optional[int] = None, special_need_id: Optional[int] = None, include_inactive: bool = False,
    service: PiarService = Depends(), access: Access = Depends(require_permission(MODULE, "ver")),
):
    """Listado según el alcance del permiso del rol (tabla role_modules)."""
    return ApiResponse(success=True, message="PIAR consultados",
                       data=service.get_piars(access, school_year, special_need_id, include_inactive))


@router.get("/me", response_model=ApiResponse[PiarResponse])
def get_my_piar(service: PiarService = Depends(), access: Access = Depends(require_permission(STUDENT_MODULE, "ver"))):
    """El estudiante consulta su PIAR vigente: ajustes, metas y avance por periodo."""
    return ApiResponse(success=True, message="PIAR consultado", data=service.get_my_piar(access.user))


@router.post("", response_model=ApiResponse[PiarResponse], status_code=201)
def create_piar(
    request: CreatePiarRequest, service: PiarService = Depends(),
    access: Access = Depends(require_permission(MODULE, "crear")),
):
    return ApiResponse(success=True, message="PIAR creado", data=service.create_piar(access, request))


# ===== Metas, ajustes y avance (rutas fijas antes de /{piar_id}) =====

@router.post("/goals", response_model=ApiResponse[PiarGoalResponse], status_code=201)
def create_goal(
    request: CreatePiarGoalRequest, service: PiarService = Depends(),
    access: Access = Depends(require_permission(MODULE, "crear")),
):
    return ApiResponse(success=True, message="Meta agregada", data=service.create_goal(access, request))


@router.put("/goals/{goal_id}/deactivate", response_model=ApiResponse[PiarGoalResponse])
def deactivate_goal(
    goal_id: int, service: PiarService = Depends(), access: Access = Depends(require_permission(MODULE, "eliminar")),
):
    return ApiResponse(success=True, message="Meta eliminada", data=service.deactivate_goal(access, goal_id))


@router.post("/adjustments", response_model=ApiResponse[PiarAdjustmentResponse], status_code=201)
def create_adjustment(
    request: CreatePiarAdjustmentRequest, service: PiarService = Depends(),
    access: Access = Depends(require_permission(MODULE, "crear")),
):
    return ApiResponse(success=True, message="Ajuste agregado", data=service.create_adjustment(access, request))


@router.put("/adjustments/{adjustment_id}/deactivate", response_model=ApiResponse[PiarAdjustmentResponse])
def deactivate_adjustment(
    adjustment_id: int, service: PiarService = Depends(),
    access: Access = Depends(require_permission(MODULE, "eliminar")),
):
    return ApiResponse(success=True, message="Ajuste eliminado", data=service.deactivate_adjustment(access, adjustment_id))


@router.put("/progress", response_model=ApiResponse[PiarProgressResponse])
def save_progress(
    request: SavePiarProgressRequest, service: PiarService = Depends(),
    access: Access = Depends(require_permission(MODULE, "editar")),
):
    """Registra o corrige el avance de una meta en un periodo."""
    return ApiResponse(success=True, message="Avance registrado", data=service.save_progress(access, request))


# ===== Un PIAR =====

@router.get("/{piar_id}", response_model=ApiResponse[PiarResponse])
def get_piar_by_id(
    piar_id: int, service: PiarService = Depends(), access: Access = Depends(require_permission(MODULE, "ver")),
):
    return ApiResponse(success=True, message="PIAR consultado", data=service.get_piar_by_id(access, piar_id))


@router.put("/{piar_id}", response_model=ApiResponse[PiarResponse])
def update_piar(
    piar_id: int, request: UpdatePiarRequest, service: PiarService = Depends(),
    access: Access = Depends(require_permission(MODULE, "editar")),
):
    return ApiResponse(success=True, message="PIAR actualizado", data=service.update_piar(access, piar_id, request))


@router.put("/{piar_id}/deactivate", response_model=ApiResponse[PiarResponse])
def deactivate_piar(
    piar_id: int, service: PiarService = Depends(), access: Access = Depends(require_permission(MODULE, "eliminar")),
):
    return ApiResponse(success=True, message="PIAR desactivado", data=service.deactivate_piar(access, piar_id))

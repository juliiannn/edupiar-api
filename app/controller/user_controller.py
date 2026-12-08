from typing import List, Optional

from fastapi import APIRouter, Depends

from app.config.jwt_authentication import Access, require_permission
from app.dto.request.user import CreateUserRequest, UpdateUserRequest
from app.dto.response.api_response import ApiResponse
from app.dto.response.user import UserResponse
from app.model import UserRole
from app.service.user_service import UserService

router = APIRouter(prefix="/users", tags=["8. Administración"])

MODULE = "Usuarios"


@router.get("", response_model=ApiResponse[List[UserResponse]])
def get_users(
    role: Optional[UserRole] = None, search: Optional[str] = None, include_inactive: bool = False,
    service: UserService = Depends(), _: Access = Depends(require_permission(MODULE, "ver")),
):
    """Filtra por rol y busca por nombre, documento o correo."""
    return ApiResponse(success=True, message="Usuarios consultados", data=service.get_users(role, search, include_inactive))


@router.get("/{user_id}", response_model=ApiResponse[UserResponse])
def get_user_by_id(user_id: int, service: UserService = Depends(), _: Access = Depends(require_permission(MODULE, "ver"))):
    return ApiResponse(success=True, message="Usuario consultado", data=service.get_user_by_id(user_id))


@router.post("", response_model=ApiResponse[UserResponse], status_code=201)
def create_user(
    request: CreateUserRequest, service: UserService = Depends(), _: Access = Depends(require_permission(MODULE, "crear")),
):
    """La contraseña inicial es el número de documento; se pide cambiarla en el primer ingreso."""
    return ApiResponse(success=True, message="Usuario creado", data=service.create_user(request))


@router.put("/{user_id}", response_model=ApiResponse[UserResponse])
def update_user(
    user_id: int, request: UpdateUserRequest, service: UserService = Depends(),
    _: Access = Depends(require_permission(MODULE, "editar")),
):
    return ApiResponse(success=True, message="Usuario actualizado", data=service.update_user(user_id, request))


@router.put("/{user_id}/deactivate", response_model=ApiResponse[UserResponse])
def deactivate_user(
    user_id: int, service: UserService = Depends(), access: Access = Depends(require_permission(MODULE, "eliminar")),
):
    return ApiResponse(success=True, message="Usuario desactivado", data=service.deactivate_user(user_id, access.user))


@router.put("/{user_id}/activate", response_model=ApiResponse[UserResponse])
def activate_user(
    user_id: int, service: UserService = Depends(), _: Access = Depends(require_permission(MODULE, "editar")),
):
    return ApiResponse(success=True, message="Usuario activado", data=service.activate_user(user_id))


@router.put("/{user_id}/reset-password", response_model=ApiResponse[UserResponse])
def reset_password(
    user_id: int, service: UserService = Depends(), _: Access = Depends(require_permission(MODULE, "editar")),
):
    """La contraseña vuelve a ser el número de documento y se pedirá cambiarla al ingresar."""
    return ApiResponse(success=True, message="Contraseña restablecida", data=service.reset_password(user_id))

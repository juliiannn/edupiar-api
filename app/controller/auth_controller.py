from typing import List

from fastapi import APIRouter, Depends

from app.config.jwt_authentication import get_active_user, get_current_user
from app.dto.request.auth import ChangePasswordRequest, LoginRequest
from app.dto.response.api_response import ApiResponse
from app.dto.response.auth import TokenResponse
from app.dto.response.role_module import MyPermissionResponse
from app.model import User
from app.service.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["1. Autenticación"])


@router.post("/login", response_model=ApiResponse[TokenResponse])
def login(request: LoginRequest, service: AuthService = Depends()):
    return ApiResponse(success=True, message="Inicio de sesión exitoso", data=service.login(request))


@router.put("/change-password", response_model=ApiResponse[TokenResponse])
def change_password(
    request: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    service: AuthService = Depends(),
):
    """Único servicio disponible mientras mustChangePassword sea true. Devuelve un token nuevo:
    el anterior deja de servir."""
    return ApiResponse(success=True, message="Contraseña actualizada", data=service.change_password(current_user, request))


@router.get("/me/permissions", response_model=ApiResponse[List[MyPermissionResponse]])
def get_my_permissions(current_user: User = Depends(get_active_user), service: AuthService = Depends()):
    """Módulos y permisos del usuario autenticado (sirve para armar el menú de la app)."""
    return ApiResponse(
        success=True, message="Permisos consultados", data=service.get_my_permissions(current_user)
    )

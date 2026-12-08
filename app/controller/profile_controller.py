from fastapi import APIRouter, Depends

from app.config.jwt_authentication import Access, require_permission
from app.dto.request.profile import UpdateProfileRequest
from app.dto.response.api_response import ApiResponse
from app.dto.response.profile import ProfileResponse
from app.service.profile_service import ProfileService

router = APIRouter(prefix="/profile", tags=["2. Perfil y horario"])

MODULE = "Mi perfil"


@router.get("", response_model=ApiResponse[ProfileResponse])
def get_my_profile(service: ProfileService = Depends(), access: Access = Depends(require_permission(MODULE, "ver"))):
    return ApiResponse(success=True, message="Perfil consultado", data=service.get_my_profile(access.user))


@router.put("", response_model=ApiResponse[ProfileResponse])
def update_my_profile(
    request: UpdateProfileRequest, service: ProfileService = Depends(),
    access: Access = Depends(require_permission(MODULE, "editar")),
):
    """Cada usuario actualiza su teléfono. Los demás datos los cambia el administrador."""
    return ApiResponse(success=True, message="Perfil actualizado", data=service.update_my_profile(access.user, request))

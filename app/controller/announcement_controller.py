from typing import List

from fastapi import APIRouter, Depends

from app.config.jwt_authentication import Access, require_permission
from app.dto.request.announcement import CreateAnnouncementRequest
from app.dto.response.announcement import AnnouncementResponse
from app.dto.response.api_response import ApiResponse
from app.service.announcement_service import AnnouncementService

router = APIRouter(prefix="/announcements", tags=["7. Comunicados"])

MODULE = "Comunicados"


@router.post("", response_model=ApiResponse[AnnouncementResponse], status_code=201)
def create_announcement(
    request: CreateAnnouncementRequest, service: AnnouncementService = Depends(),
    access: Access = Depends(require_permission(MODULE, "crear")),
):
    return ApiResponse(success=True, message="Comunicado publicado",
                       data=service.create_announcement(request, access.user))


@router.get("", response_model=ApiResponse[List[AnnouncementResponse]])
def get_all_announcements(service: AnnouncementService = Depends(), _: Access = Depends(require_permission(MODULE, "ver"))):
    """Comunicados activos, del más reciente al más antiguo."""
    return ApiResponse(success=True, message="Comunicados consultados", data=service.get_all_announcements())


@router.get("/{announcement_id}", response_model=ApiResponse[AnnouncementResponse])
def get_announcement_by_id(
    announcement_id: int, service: AnnouncementService = Depends(), _: Access = Depends(require_permission(MODULE, "ver")),
):
    return ApiResponse(success=True, message="Comunicado consultado", data=service.get_announcement_by_id(announcement_id))


@router.put("/{announcement_id}", response_model=ApiResponse[AnnouncementResponse])
def update_announcement(
    announcement_id: int, request: CreateAnnouncementRequest, service: AnnouncementService = Depends(),
    _: Access = Depends(require_permission(MODULE, "editar")),
):
    return ApiResponse(success=True, message="Comunicado actualizado",
                       data=service.update_announcement(announcement_id, request))


@router.put("/{announcement_id}/deactivate", response_model=ApiResponse[AnnouncementResponse])
def deactivate_announcement(
    announcement_id: int, service: AnnouncementService = Depends(),
    _: Access = Depends(require_permission(MODULE, "eliminar")),
):
    return ApiResponse(success=True, message="Comunicado retirado", data=service.deactivate_announcement(announcement_id))

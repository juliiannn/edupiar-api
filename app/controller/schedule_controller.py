from typing import List, Optional

from fastapi import APIRouter, Depends

from app.config.jwt_authentication import Access, require_permission
from app.dto.request.schedule import CreateScheduleRequest
from app.dto.response.api_response import ApiResponse
from app.dto.response.schedule import ScheduleResponse
from app.model import DayOfWeek
from app.service.schedule_service import ScheduleService

router = APIRouter(prefix="/schedules", tags=["2. Perfil y horario", "8. Administración"])

MODULE = "Horarios"
MY_MODULE = "Mi horario"


@router.get("/me", response_model=ApiResponse[List[ScheduleResponse]])
def get_my_schedule(
    day_of_week: Optional[DayOfWeek] = None, service: ScheduleService = Depends(),
    access: Access = Depends(require_permission(MY_MODULE, "ver")),
):
    """Horario del docente o del estudiante. Con ?day_of_week=MONDAY se ven solo las clases de ese día."""
    return ApiResponse(success=True, message="Horario consultado", data=service.get_my_schedule(access.user, day_of_week))


@router.get("", response_model=ApiResponse[List[ScheduleResponse]])
def get_schedules(
    course_id: Optional[int] = None, teacher_id: Optional[int] = None, service: ScheduleService = Depends(),
    _: Access = Depends(require_permission(MODULE, "ver")),
):
    return ApiResponse(success=True, message="Horarios consultados", data=service.get_schedules(course_id, teacher_id))


@router.post("", response_model=ApiResponse[ScheduleResponse], status_code=201)
def create_schedule(
    request: CreateScheduleRequest, service: ScheduleService = Depends(),
    _: Access = Depends(require_permission(MODULE, "crear")),
):
    return ApiResponse(success=True, message="Horario creado", data=service.create_schedule(request))


@router.put("/{schedule_id}", response_model=ApiResponse[ScheduleResponse])
def update_schedule(
    schedule_id: int, request: CreateScheduleRequest, service: ScheduleService = Depends(),
    _: Access = Depends(require_permission(MODULE, "editar")),
):
    return ApiResponse(success=True, message="Horario actualizado", data=service.update_schedule(schedule_id, request))


@router.put("/{schedule_id}/deactivate", response_model=ApiResponse[ScheduleResponse])
def deactivate_schedule(
    schedule_id: int, service: ScheduleService = Depends(),
    _: Access = Depends(require_permission(MODULE, "eliminar")),
):
    return ApiResponse(success=True, message="Horario desactivado", data=service.deactivate_schedule(schedule_id))

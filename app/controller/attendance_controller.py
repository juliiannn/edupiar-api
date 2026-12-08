from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends

from app.config.jwt_authentication import Access, require_permission
from app.dto.request.attendance import BulkAttendanceRequest
from app.dto.response.api_response import ApiResponse
from app.dto.response.attendance import AttendanceResponse, AttendanceSheetRowResponse
from app.service.attendance_service import AttendanceService

router = APIRouter(prefix="/attendances", tags=["3. Asistencia"])

MODULE = "Asistencia"
MY_MODULE = "Mi asistencia"


@router.get("/sheet", response_model=ApiResponse[List[AttendanceSheetRowResponse]])
def get_sheet(
    course_subject_id: int, day: Optional[date] = None, service: AttendanceService = Depends(),
    access: Access = Depends(require_permission(MODULE, "ver")),
):
    """Estudiantes de la clase con su estado en la fecha ?day=AAAA-MM-DD (por defecto, hoy)."""
    return ApiResponse(success=True, message="Asistencia consultada",
                       data=service.get_sheet(access, course_subject_id, day))


@router.post("/bulk", response_model=ApiResponse[None])
def save_bulk(
    request: BulkAttendanceRequest, service: AttendanceService = Depends(),
    access: Access = Depends(require_permission(MODULE, "crear")),
):
    saved = service.save_bulk(access, request)
    return ApiResponse(success=True, message=f"Asistencia guardada para {saved} estudiantes", data=None)


@router.get("/me", response_model=ApiResponse[List[AttendanceResponse]])
def get_my_attendance(
    subject_id: Optional[int] = None, service: AttendanceService = Depends(),
    access: Access = Depends(require_permission(MY_MODULE, "ver")),
):
    return ApiResponse(success=True, message="Asistencia consultada",
                       data=service.get_my_attendance(access.user, subject_id))

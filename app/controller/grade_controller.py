from typing import List, Optional

from fastapi import APIRouter, Depends

from app.config.jwt_authentication import Access, require_permission
from app.dto.request.grade import BulkGradeRequest
from app.dto.response.api_response import ApiResponse
from app.dto.response.grade import GradeResponse, GradeSheetRowResponse
from app.model import Period
from app.service.grade_service import GradeService

router = APIRouter(prefix="/grades", tags=["4. Calificaciones"])

MODULE = "Notas"
MY_MODULE = "Mis notas"


@router.get("/sheet", response_model=ApiResponse[List[GradeSheetRowResponse]])
def get_sheet(
    course_subject_id: int, period: Period, service: GradeService = Depends(),
    access: Access = Depends(require_permission(MODULE, "ver")),
):
    """Planilla de la clase en un periodo (PERIOD_1 a PERIOD_4)."""
    return ApiResponse(success=True, message="Notas consultadas", data=service.get_sheet(access, course_subject_id, period))


@router.post("/bulk", response_model=ApiResponse[None])
def save_bulk(
    request: BulkGradeRequest, service: GradeService = Depends(),
    access: Access = Depends(require_permission(MODULE, "crear")),
):
    saved = service.save_bulk(access, request)
    return ApiResponse(success=True, message=f"Se guardaron {saved} notas", data=None)


@router.get("/me", response_model=ApiResponse[List[GradeResponse]])
def get_my_grades(
    period: Optional[Period] = None, service: GradeService = Depends(),
    access: Access = Depends(require_permission(MY_MODULE, "ver")),
):
    return ApiResponse(success=True, message="Notas consultadas", data=service.get_my_grades(access.user, period))

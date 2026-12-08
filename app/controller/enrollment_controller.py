from typing import List, Optional

from fastapi import APIRouter, Depends

from app.config.jwt_authentication import Access, require_permission
from app.dto.request.enrollment import CreateEnrollmentRequest
from app.dto.response.api_response import ApiResponse
from app.dto.response.enrollment import EnrollmentResponse
from app.service.enrollment_service import EnrollmentService

router = APIRouter(prefix="/enrollments", tags=["8. Administración"])

MODULE = "Matrículas"


@router.get("", response_model=ApiResponse[List[EnrollmentResponse]])
def get_enrollments(
    course_id: Optional[int] = None, include_cancelled: bool = False, service: EnrollmentService = Depends(),
    _: Access = Depends(require_permission(MODULE, "ver")),
):
    return ApiResponse(success=True, message="Matrículas consultadas",
                       data=service.get_enrollments(course_id, include_cancelled))


@router.post("", response_model=ApiResponse[EnrollmentResponse], status_code=201)
def create_enrollment(
    request: CreateEnrollmentRequest, service: EnrollmentService = Depends(),
    _: Access = Depends(require_permission(MODULE, "crear")),
):
    return ApiResponse(success=True, message="Estudiante matriculado", data=service.create_enrollment(request))


@router.put("/{enrollment_id}/cancel", response_model=ApiResponse[EnrollmentResponse])
def cancel_enrollment(
    enrollment_id: int, service: EnrollmentService = Depends(),
    _: Access = Depends(require_permission(MODULE, "eliminar")),
):
    return ApiResponse(success=True, message="Matrícula cancelada", data=service.cancel_enrollment(enrollment_id))

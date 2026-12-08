from fastapi import APIRouter, Depends

from app.config.jwt_authentication import Access, require_permission
from app.dto.response.api_response import ApiResponse
from app.dto.response.report_card import ReportCardResponse
from app.service.report_card_service import ReportCardService

router = APIRouter(prefix="/report-cards", tags=["4. Calificaciones"])


@router.get("/me", response_model=ApiResponse[ReportCardResponse])
def get_my_report_card(
    service: ReportCardService = Depends(), access: Access = Depends(require_permission("Mis notas", "ver")),
):
    """Boletín del estudiante autenticado."""
    return ApiResponse(success=True, message="Boletín consultado", data=service.get_my_report_card(access.user))


@router.get("/student/{student_id}", response_model=ApiResponse[ReportCardResponse])
def get_report_card_by_student(
    student_id: int, service: ReportCardService = Depends(),
    access: Access = Depends(require_permission("Notas", "ver")),
):
    """Boletín de un estudiante (directivos: cualquiera; docente: estudiantes de sus cursos)."""
    return ApiResponse(success=True, message="Boletín consultado",
                       data=service.get_report_card_by_student(access, student_id))

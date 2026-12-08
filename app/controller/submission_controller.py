from typing import List

from fastapi import APIRouter, Depends

from app.config.jwt_authentication import Access, require_permission
from app.dto.request.submission import CreateSubmissionRequest, GradeSubmissionRequest, UpdateSubmissionRequest
from app.dto.response.api_response import ApiResponse
from app.dto.response.submission import SubmissionResponse
from app.service.submission_service import SubmissionService

router = APIRouter(prefix="/submissions", tags=["5. Actividades y entregas"])

MODULE = "Entregas"
MY_MODULE = "Mis entregas"


@router.get("/me", response_model=ApiResponse[List[SubmissionResponse]])
def get_my_submissions(
    service: SubmissionService = Depends(), access: Access = Depends(require_permission(MY_MODULE, "ver")),
):
    return ApiResponse(success=True, message="Entregas consultadas", data=service.get_my_submissions(access.user))


@router.post("", response_model=ApiResponse[SubmissionResponse], status_code=201)
def create_submission(
    request: CreateSubmissionRequest, service: SubmissionService = Depends(),
    access: Access = Depends(require_permission(MY_MODULE, "crear")),
):
    """El estudiante envía su respuesta en texto."""
    return ApiResponse(success=True, message="Entrega enviada", data=service.create_submission(access.user, request))


@router.put("/{submission_id}", response_model=ApiResponse[SubmissionResponse])
def update_submission(
    submission_id: int, request: UpdateSubmissionRequest, service: SubmissionService = Depends(),
    access: Access = Depends(require_permission(MY_MODULE, "editar")),
):
    """Corrige la respuesta mientras el docente no la haya calificado."""
    return ApiResponse(success=True, message="Entrega actualizada",
                       data=service.update_submission(access.user, submission_id, request))


@router.put("/{submission_id}/deactivate", response_model=ApiResponse[SubmissionResponse])
def deactivate_submission(
    submission_id: int, service: SubmissionService = Depends(),
    access: Access = Depends(require_permission(MY_MODULE, "eliminar")),
):
    return ApiResponse(success=True, message="Entrega desactivada",
                       data=service.deactivate_submission(access.user, submission_id))


@router.get("/assignment/{assignment_id}", response_model=ApiResponse[List[SubmissionResponse]])
def get_by_assignment(
    assignment_id: int, service: SubmissionService = Depends(),
    access: Access = Depends(require_permission(MODULE, "ver")),
):
    """Respuestas de los estudiantes a una actividad (docente de la clase y directivos)."""
    return ApiResponse(success=True, message="Entregas consultadas", data=service.get_by_assignment(access, assignment_id))


@router.put("/{submission_id}/grade", response_model=ApiResponse[SubmissionResponse])
def grade_submission(
    submission_id: int, request: GradeSubmissionRequest, service: SubmissionService = Depends(),
    access: Access = Depends(require_permission(MODULE, "editar")),
):
    """El docente de la clase califica con nota y retroalimentación (también puede corregir la nota)."""
    return ApiResponse(success=True, message="Entrega calificada",
                       data=service.grade_submission(access, submission_id, request))

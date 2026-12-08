from typing import List, Optional

from fastapi import APIRouter, Depends

from app.config.jwt_authentication import Access, require_permission
from app.dto.request.assignment import CreateAssignmentRequest, UpdateAssignmentRequest
from app.dto.response.api_response import ApiResponse
from app.dto.response.assignment import AssignmentResponse
from app.service.assignment_service import AssignmentService

router = APIRouter(prefix="/assignments", tags=["5. Actividades y entregas"])

MODULE = "Actividades"
MY_MODULE = "Mis actividades"


@router.get("/me", response_model=ApiResponse[List[AssignmentResponse]])
def get_my_assignments(
    course_subject_id: Optional[int] = None, service: AssignmentService = Depends(),
    access: Access = Depends(require_permission(MY_MODULE, "ver")),
):
    """Actividades del curso del estudiante, cada una con su entrega en mySubmission."""
    return ApiResponse(success=True, message="Actividades consultadas",
                       data=service.get_my_assignments(access.user, course_subject_id))


@router.get("", response_model=ApiResponse[List[AssignmentResponse]])
def get_assignments(
    course_subject_id: Optional[int] = None, service: AssignmentService = Depends(),
    access: Access = Depends(require_permission(MODULE, "ver")),
):
    return ApiResponse(success=True, message="Actividades consultadas",
                       data=service.get_assignments(access, course_subject_id))


@router.get("/{assignment_id}", response_model=ApiResponse[AssignmentResponse])
def get_assignment_by_id(
    assignment_id: int, service: AssignmentService = Depends(),
    access: Access = Depends(require_permission(MODULE, "ver")),
):
    return ApiResponse(success=True, message="Actividad consultada",
                       data=service.get_assignment_by_id(access, assignment_id))


@router.post("", response_model=ApiResponse[AssignmentResponse], status_code=201)
def create_assignment(
    request: CreateAssignmentRequest, service: AssignmentService = Depends(),
    access: Access = Depends(require_permission(MODULE, "crear")),
):
    return ApiResponse(success=True, message="Actividad creada", data=service.create_assignment(access, request))


@router.put("/{assignment_id}", response_model=ApiResponse[AssignmentResponse])
def update_assignment(
    assignment_id: int, request: UpdateAssignmentRequest, service: AssignmentService = Depends(),
    access: Access = Depends(require_permission(MODULE, "editar")),
):
    return ApiResponse(success=True, message="Actividad actualizada",
                       data=service.update_assignment(access, assignment_id, request))


@router.put("/{assignment_id}/deactivate", response_model=ApiResponse[AssignmentResponse])
def deactivate_assignment(
    assignment_id: int, service: AssignmentService = Depends(),
    access: Access = Depends(require_permission(MODULE, "eliminar")),
):
    return ApiResponse(success=True, message="Actividad desactivada",
                       data=service.deactivate_assignment(access, assignment_id))

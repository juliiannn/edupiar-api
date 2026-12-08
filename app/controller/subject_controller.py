from typing import List

from fastapi import APIRouter, Depends

from app.config.jwt_authentication import Access, require_permission
from app.dto.request.subject import CreateSubjectRequest
from app.dto.response.api_response import ApiResponse
from app.dto.response.subject import SubjectResponse
from app.service.subject_service import SubjectService

router = APIRouter(prefix="/subjects", tags=["8. Administración"])

MODULE = "Cursos y materias"


@router.get("", response_model=ApiResponse[List[SubjectResponse]])
def get_subjects(
    include_inactive: bool = False, service: SubjectService = Depends(), _: Access = Depends(require_permission(MODULE, "ver")),
):
    return ApiResponse(success=True, message="Consulta exitosa", data=service.get_subjects(include_inactive))


@router.post("", response_model=ApiResponse[SubjectResponse], status_code=201)
def create_subject(
    request: CreateSubjectRequest, service: SubjectService = Depends(), _: Access = Depends(require_permission(MODULE, "crear")),
):
    return ApiResponse(success=True, message="Registro creada", data=service.create_subject(request))


@router.put("/{subject_id}", response_model=ApiResponse[SubjectResponse])
def update_subject(
    subject_id: int, request: CreateSubjectRequest, service: SubjectService = Depends(),
    _: Access = Depends(require_permission(MODULE, "editar")),
):
    return ApiResponse(success=True, message="Registro actualizada", data=service.update_subject(subject_id, request))


@router.put("/{subject_id}/deactivate", response_model=ApiResponse[SubjectResponse])
def deactivate_subject(
    subject_id: int, service: SubjectService = Depends(), _: Access = Depends(require_permission(MODULE, "eliminar")),
):
    return ApiResponse(success=True, message="Registro desactivada", data=service.deactivate_subject(subject_id))

from typing import List, Optional

from fastapi import APIRouter, Depends

from app.config.jwt_authentication import Access, require_permission
from app.dto.request.course_subject import CreateCourseSubjectRequest, UpdateCourseSubjectRequest
from app.dto.response.api_response import ApiResponse
from app.dto.response.course_subject import CourseSubjectResponse
from app.service.course_subject_service import CourseSubjectService

router = APIRouter(prefix="/course-subjects", tags=["8. Administración"])

MODULE = "Asignaciones"


@router.get("/classes", response_model=ApiResponse[List[CourseSubjectResponse]], tags=["Clases"])
def get_my_classes(
    course_id: Optional[int] = None, service: CourseSubjectService = Depends(),
    access: Access = Depends(require_permission("Asistencia", "ver")),
):
    """Clases para Asistencia, Notas y Actividades: el docente ve las suyas; los directivos, todas.
    Cada clase trae el id (courseSubjectId) que usan esos módulos."""
    return ApiResponse(success=True, message="Clases consultadas", data=service.get_my_classes(access, course_id))


@router.get("", response_model=ApiResponse[List[CourseSubjectResponse]])
def get_course_subjects(
    course_id: Optional[int] = None, teacher_id: Optional[int] = None, service: CourseSubjectService = Depends(),
    _: Access = Depends(require_permission(MODULE, "ver")),
):
    return ApiResponse(success=True, message="Asignaciones consultadas",
                       data=service.get_course_subjects(course_id, teacher_id))


@router.post("", response_model=ApiResponse[CourseSubjectResponse], status_code=201)
def create_course_subject(
    request: CreateCourseSubjectRequest, service: CourseSubjectService = Depends(),
    _: Access = Depends(require_permission(MODULE, "crear")),
):
    return ApiResponse(success=True, message="Asignación creada", data=service.create_course_subject(request))


@router.put("/{course_subject_id}", response_model=ApiResponse[CourseSubjectResponse])
def update_course_subject(
    course_subject_id: int, request: UpdateCourseSubjectRequest, service: CourseSubjectService = Depends(),
    _: Access = Depends(require_permission(MODULE, "editar")),
):
    """Cambia el docente que dicta la materia en el curso."""
    return ApiResponse(success=True, message="Asignación actualizada",
                       data=service.update_course_subject(course_subject_id, request))


@router.put("/{course_subject_id}/deactivate", response_model=ApiResponse[CourseSubjectResponse])
def deactivate_course_subject(
    course_subject_id: int, service: CourseSubjectService = Depends(),
    _: Access = Depends(require_permission(MODULE, "eliminar")),
):
    return ApiResponse(success=True, message="Asignación desactivada",
                       data=service.deactivate_course_subject(course_subject_id))

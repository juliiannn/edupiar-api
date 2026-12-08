from typing import List

from fastapi import APIRouter, Depends

from app.config.jwt_authentication import Access, require_permission
from app.dto.request.course import CreateCourseRequest
from app.dto.response.api_response import ApiResponse
from app.dto.response.course import CourseResponse
from app.service.course_service import CourseService

router = APIRouter(prefix="/courses", tags=["8. Administración"])

MODULE = "Cursos y materias"


@router.get("", response_model=ApiResponse[List[CourseResponse]])
def get_courses(
    school_year: int | None = None, include_inactive: bool = False, service: CourseService = Depends(), _: Access = Depends(require_permission(MODULE, "ver")),
):
    return ApiResponse(success=True, message="Consulta exitosa", data=service.get_courses(school_year, include_inactive))


@router.post("", response_model=ApiResponse[CourseResponse], status_code=201)
def create_course(
    request: CreateCourseRequest, service: CourseService = Depends(), _: Access = Depends(require_permission(MODULE, "crear")),
):
    return ApiResponse(success=True, message="Registro creado", data=service.create_course(request))


@router.put("/{course_id}", response_model=ApiResponse[CourseResponse])
def update_course(
    course_id: int, request: CreateCourseRequest, service: CourseService = Depends(),
    _: Access = Depends(require_permission(MODULE, "editar")),
):
    return ApiResponse(success=True, message="Registro actualizado", data=service.update_course(course_id, request))


@router.put("/{course_id}/deactivate", response_model=ApiResponse[CourseResponse])
def deactivate_course(
    course_id: int, service: CourseService = Depends(), _: Access = Depends(require_permission(MODULE, "eliminar")),
):
    return ApiResponse(success=True, message="Registro desactivado", data=service.deactivate_course(course_id))

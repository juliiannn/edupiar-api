from typing import List, Optional

from fastapi import Depends

from app.config.access import Access
from app.dto.request.course_subject import CreateCourseSubjectRequest, UpdateCourseSubjectRequest
from app.dto.response.course_subject import CourseSubjectResponse
from app.exception import DuplicateResourceException, ResourceNotFoundException
from app.model import CourseSubject, PermissionScope
from app.repository.course_subject_repository import CourseSubjectRepository
from app.repository.teacher_repository import TeacherRepository
from app.service.course_service import CourseService
from app.service.current_user_service import CurrentUserService
from app.service.subject_service import SubjectService


class CourseSubjectService:
    """Asignaciones: qué docente dicta cada materia en cada curso (cada asignación es una "clase")."""

    def __init__(
        self,
        course_subject_repository: CourseSubjectRepository = Depends(),
        teacher_repository: TeacherRepository = Depends(),
        current_user_service: CurrentUserService = Depends(),
        course_service: CourseService = Depends(),
        subject_service: SubjectService = Depends(),
    ):
        self.course_subject_repository = course_subject_repository
        self.teacher_repository = teacher_repository
        self.current_user_service = current_user_service
        self.course_service = course_service
        self.subject_service = subject_service

    @staticmethod
    def to_response(cs: CourseSubject) -> CourseSubjectResponse:
        return CourseSubjectResponse(
            id=cs.id, course_id=cs.course_id, course_name=cs.course.name, subject_id=cs.subject_id,
            subject_name=cs.subject.name, teacher_id=cs.teacher_id, teacher_name=cs.teacher.user.full_name,
        )

    def find_or_404(self, course_subject_id: int) -> CourseSubject:
        cs = self.course_subject_repository.find_active_by_id(course_subject_id)
        if cs is None:
            raise ResourceNotFoundException(f"Asignación con id {course_subject_id} no encontrada")
        return cs

    def _ensure_teacher(self, teacher_id: int) -> None:
        if self.teacher_repository.find_active_by_id(teacher_id) is None:
            raise ResourceNotFoundException(f"Docente con id {teacher_id} no encontrado")

    def get_course_subjects(self, course_id: Optional[int], teacher_id: Optional[int]) -> List[CourseSubjectResponse]:
        return [self.to_response(cs) for cs in self.course_subject_repository.find_all_active(course_id, teacher_id)]

    def get_my_classes(self, access: Access, course_id: Optional[int]) -> List[CourseSubjectResponse]:
        """Clases para asistencia, notas y actividades: el docente (ASSIGNED) ve las suyas; los directivos, todas."""
        teacher_id = None
        if access.scope == PermissionScope.ASSIGNED:
            teacher_id = self.current_user_service.require_teacher(access.user).id
        return [self.to_response(cs) for cs in self.course_subject_repository.find_all_active(course_id, teacher_id)]

    def create_course_subject(self, request: CreateCourseSubjectRequest) -> CourseSubjectResponse:
        self.course_service.find_or_404(request.course_id)
        self.subject_service.find_or_404(request.subject_id)
        self._ensure_teacher(request.teacher_id)
        existing = self.course_subject_repository.find_by_course_and_subject(request.course_id, request.subject_id)
        if existing is not None and existing.estado:
            raise DuplicateResourceException("Esa materia ya está asignada en ese curso. Cambie el docente de la asignación")
        if existing is not None:   # estaba desactivada: se reutiliza
            existing.teacher_id, existing.estado = request.teacher_id, True
            self.course_subject_repository.commit()
            self.course_subject_repository.refresh(existing)
            return self.to_response(existing)
        cs = CourseSubject(course_id=request.course_id, subject_id=request.subject_id, teacher_id=request.teacher_id)
        return self.to_response(self.course_subject_repository.save(cs))

    def update_course_subject(self, course_subject_id: int, request: UpdateCourseSubjectRequest) -> CourseSubjectResponse:
        cs = self.find_or_404(course_subject_id)
        self._ensure_teacher(request.teacher_id)
        cs.teacher_id = request.teacher_id
        self.course_subject_repository.commit()
        self.course_subject_repository.refresh(cs)
        return self.to_response(cs)

    def deactivate_course_subject(self, course_subject_id: int) -> CourseSubjectResponse:
        cs = self.find_or_404(course_subject_id)
        cs.estado = False
        self.course_subject_repository.commit()
        self.course_subject_repository.refresh(cs)
        return self.to_response(cs)

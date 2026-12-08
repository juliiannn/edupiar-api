from datetime import date
from typing import List, Optional

from fastapi import Depends

from app.config.access import Access
from app.dto.request.assignment import CreateAssignmentRequest, UpdateAssignmentRequest
from app.dto.response.assignment import AssignmentResponse
from app.exception import ForbiddenOperationException, InvalidRequestException, ResourceNotFoundException
from app.model import Assignment, PermissionScope, Student, User
from app.repository.assignment_repository import AssignmentRepository
from app.repository.submission_repository import SubmissionRepository
from app.service.current_user_service import CurrentUserService
from app.service.submission_service import SubmissionService


class AssignmentService:
    """Actividades: el docente las publica para sus clases; los estudiantes del curso las responden."""

    def __init__(
        self,
        assignment_repository: AssignmentRepository = Depends(),
        submission_repository: SubmissionRepository = Depends(),
        current_user_service: CurrentUserService = Depends(),
    ):
        self.assignment_repository = assignment_repository
        self.submission_repository = submission_repository
        self.current_user_service = current_user_service

    def to_response(self, a: Assignment, student: Optional[Student] = None) -> AssignmentResponse:
        cs = a.course_subject
        response = AssignmentResponse(
            id=a.id, course_subject_id=cs.id, course_name=cs.course.name, subject_name=cs.subject.name,
            teacher_name=cs.teacher.user.full_name, title=a.title, description=a.description, due_date=a.due_date,
        )
        if student is not None:
            mine = self.submission_repository.find_by_assignment_and_student(a.id, student.id)
            response.my_submission = SubmissionService.to_response(mine) if mine and mine.estado else None
        else:
            response.submissions_count = self.submission_repository.count_active_by_assignment(a.id)
        return response

    def find_in_scope(self, access: Access, assignment_id: int) -> Assignment:
        assignment = self.assignment_repository.find_active_by_id(assignment_id)
        if assignment is None:
            raise ResourceNotFoundException(f"Actividad con id {assignment_id} no encontrada")
        self.current_user_service.find_course_subject_in_scope(access, assignment.course_subject_id)
        return assignment

    def get_assignments(self, access: Access, course_subject_id: Optional[int]) -> List[AssignmentResponse]:
        teacher_id = None
        if access.scope == PermissionScope.ASSIGNED:
            teacher_id = self.current_user_service.require_teacher(access.user).id
        return [self.to_response(a) for a in self.assignment_repository.find_all_active(course_subject_id, teacher_id)]

    def get_assignment_by_id(self, access: Access, assignment_id: int) -> AssignmentResponse:
        return self.to_response(self.find_in_scope(access, assignment_id))

    def get_my_assignments(self, current_user: User, course_subject_id: Optional[int]) -> List[AssignmentResponse]:
        """Actividades del curso del estudiante, cada una con su entrega (si ya respondió)."""
        student = self.current_user_service.require_student(current_user)
        course_id = self.current_user_service.get_current_course_id(student.id)
        if course_id is None:
            return []
        assignments = self.assignment_repository.find_all_active(course_subject_id=course_subject_id, course_id=course_id)
        return [self.to_response(a, student=student) for a in assignments]

    def _ensure_teacher(self, access: Access) -> None:
        if access.scope != PermissionScope.ASSIGNED:
            raise ForbiddenOperationException("Solo el docente de la clase gestiona sus actividades")

    def create_assignment(self, access: Access, request: CreateAssignmentRequest) -> AssignmentResponse:
        self._ensure_teacher(access)
        self.current_user_service.find_course_subject_in_scope(access, request.course_subject_id)
        if request.due_date < date.today():
            raise InvalidRequestException("La fecha límite no puede ser una fecha pasada")
        assignment = Assignment(course_subject_id=request.course_subject_id, title=request.title,
                                description=request.description, due_date=request.due_date)
        return self.to_response(self.assignment_repository.save(assignment))

    def update_assignment(self, access: Access, assignment_id: int, request: UpdateAssignmentRequest) -> AssignmentResponse:
        self._ensure_teacher(access)
        assignment = self.find_in_scope(access, assignment_id)
        assignment.title, assignment.description, assignment.due_date = request.title, request.description, request.due_date
        self.assignment_repository.commit()
        self.assignment_repository.refresh(assignment)
        return self.to_response(assignment)

    def deactivate_assignment(self, access: Access, assignment_id: int) -> AssignmentResponse:
        self._ensure_teacher(access)
        assignment = self.find_in_scope(access, assignment_id)
        assignment.estado = False
        self.assignment_repository.commit()
        self.assignment_repository.refresh(assignment)
        return self.to_response(assignment)

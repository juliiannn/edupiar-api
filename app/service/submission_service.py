from datetime import date, datetime
from decimal import Decimal
from typing import List

from fastapi import Depends

from app.config.access import Access
from app.dto.request.submission import CreateSubmissionRequest, GradeSubmissionRequest, UpdateSubmissionRequest
from app.dto.response.submission import SubmissionResponse
from app.exception import ForbiddenOperationException, InvalidRequestException, ResourceNotFoundException
from app.model import Assignment, PermissionScope, Submission, User
from app.repository.assignment_repository import AssignmentRepository
from app.repository.submission_repository import SubmissionRepository
from app.service.current_user_service import CurrentUserService


class SubmissionService:
    """Entregas: el estudiante responde en texto y la corrige mientras no esté calificada; el docente califica."""

    def __init__(
        self,
        submission_repository: SubmissionRepository = Depends(),
        assignment_repository: AssignmentRepository = Depends(),
        current_user_service: CurrentUserService = Depends(),
    ):
        self.submission_repository = submission_repository
        self.assignment_repository = assignment_repository
        self.current_user_service = current_user_service

    @staticmethod
    def to_response(s: Submission) -> SubmissionResponse:
        return SubmissionResponse(
            id=s.id, assignment_id=s.assignment_id, assignment_title=s.assignment.title, student_id=s.student_id,
            student_name=s.student.user.full_name, contenido=s.contenido, nota=s.nota, retroalimentacion=s.retroalimentacion,
            calificado=s.nota is not None, calificado_por_nombre=s.grader.user.full_name if s.grader else None,
            fecha_calificacion=s.fecha_calificacion, creado=s.creado, actualizado=s.actualizado,
        )

    def _find_own(self, current_user: User, submission_id: int) -> Submission:
        student = self.current_user_service.require_student(current_user)
        s = self.submission_repository.find_active_by_id(submission_id)
        if s is None or s.student_id != student.id:
            raise ResourceNotFoundException(f"Entrega con id {submission_id} no encontrada")
        return s

    @staticmethod
    def _ensure_before_due_date(assignment: Assignment) -> None:
        """Después de la fecha límite ya no se puede entregar ni modificar la entrega."""
        if date.today() > assignment.due_date:
            raise InvalidRequestException(
                f"La fecha límite de la actividad ({assignment.due_date:%d/%m/%Y}) ya pasó; "
                "ya no se puede entregar ni modificar la entrega")

    @staticmethod
    def _ensure_not_graded(s: Submission) -> None:
        if s.nota is not None:
            raise InvalidRequestException("La entrega ya fue calificada y no se puede modificar")

    # ----- docente y directivos -----
    def get_by_assignment(self, access: Access, assignment_id: int) -> List[SubmissionResponse]:
        assignment = self.assignment_repository.find_active_by_id(assignment_id)
        if assignment is None:
            raise ResourceNotFoundException(f"Actividad con id {assignment_id} no encontrada")
        self.current_user_service.find_course_subject_in_scope(access, assignment.course_subject_id)
        return [self.to_response(s) for s in self.submission_repository.find_active_by_assignment(assignment_id)]

    def grade_submission(self, access: Access, submission_id: int, request: GradeSubmissionRequest) -> SubmissionResponse:
        if access.scope != PermissionScope.ASSIGNED:
            raise ForbiddenOperationException("Solo el docente de la clase califica las entregas")
        s = self.submission_repository.find_active_by_id(submission_id)
        if s is None:
            raise ResourceNotFoundException(f"Entrega con id {submission_id} no encontrada")
        self.current_user_service.find_course_subject_in_scope(access, s.assignment.course_subject_id)
        s.nota = Decimal(request.nota).quantize(Decimal("0.1"))
        s.retroalimentacion = request.retroalimentacion
        s.calificado_por = self.current_user_service.require_teacher(access.user).id
        s.fecha_calificacion = datetime.now()
        self.submission_repository.commit()
        self.submission_repository.refresh(s)
        return self.to_response(s)

    # ----- estudiante -----
    def get_my_submissions(self, current_user: User) -> List[SubmissionResponse]:
        student = self.current_user_service.require_student(current_user)
        return [self.to_response(s) for s in self.submission_repository.find_active_by_student(student.id)]

    def create_submission(self, current_user: User, request: CreateSubmissionRequest) -> SubmissionResponse:
        """Envía la respuesta. Si ya existía (aunque esté desactivada), se reutiliza el registro."""
        assignment = self.assignment_repository.find_active_by_id(request.assignment_id)
        if assignment is None:
            raise ResourceNotFoundException(f"Actividad con id {request.assignment_id} no encontrada")
        student = self.current_user_service.require_student(current_user)
        if self.current_user_service.get_current_course_id(student.id) != assignment.course_subject.course_id:
            raise ForbiddenOperationException("La actividad no es de su curso")
        self._ensure_before_due_date(assignment)
        existing = self.submission_repository.find_by_assignment_and_student(assignment.id, student.id)
        if existing is not None and existing.estado:
            self._ensure_not_graded(existing)
        if existing is not None:
            existing.contenido, existing.estado = request.contenido, True
            existing.nota = existing.retroalimentacion = existing.calificado_por = existing.fecha_calificacion = None
            self.submission_repository.commit()
            self.submission_repository.refresh(existing)
            return self.to_response(existing)
        s = Submission(assignment_id=assignment.id, student_id=student.id, contenido=request.contenido)
        return self.to_response(self.submission_repository.save(s))

    def update_submission(self, current_user: User, submission_id: int, request: UpdateSubmissionRequest) -> SubmissionResponse:
        s = self._find_own(current_user, submission_id)
        self._ensure_not_graded(s)
        self._ensure_before_due_date(s.assignment)
        s.contenido = request.contenido
        self.submission_repository.commit()
        self.submission_repository.refresh(s)
        return self.to_response(s)

    def deactivate_submission(self, current_user: User, submission_id: int) -> SubmissionResponse:
        s = self._find_own(current_user, submission_id)
        self._ensure_not_graded(s)
        self._ensure_before_due_date(s.assignment)
        s.estado = False
        self.submission_repository.commit()
        self.submission_repository.refresh(s)
        return self.to_response(s)

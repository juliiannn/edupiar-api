from decimal import Decimal
from typing import List, Optional

from fastapi import Depends

from app.config.access import Access
from app.config.grade_scale import is_passing
from app.dto.request.grade import BulkGradeRequest
from app.dto.response.grade import GradeResponse, GradeSheetRowResponse
from app.exception import ForbiddenOperationException, InvalidRequestException
from app.model import Grade, PermissionScope, Period, User
from app.repository.enrollment_repository import EnrollmentRepository
from app.repository.grade_repository import GradeRepository
from app.service.current_user_service import CurrentUserService

_PERIOD_ORDER = {p: i for i, p in enumerate(Period)}


class GradeService:

    def __init__(
        self,
        grade_repository: GradeRepository = Depends(),
        enrollment_repository: EnrollmentRepository = Depends(),
        current_user_service: CurrentUserService = Depends(),
    ):
        self.grade_repository = grade_repository
        self.enrollment_repository = enrollment_repository
        self.current_user_service = current_user_service

    def get_sheet(self, access: Access, course_subject_id: int, period: Period) -> List[GradeSheetRowResponse]:
        """Planilla de la clase en un periodo: cada estudiante con su nota, si ya la tiene."""
        cs = self.current_user_service.find_course_subject_in_scope(access, course_subject_id)
        values = {g.student_id: g.value for g in self.grade_repository.find_by_course_subject_and_period(cs.id, period)}
        return [
            GradeSheetRowResponse(student_id=s.id, student_name=s.user.full_name, student_document=s.user.document,
                                  value=values.get(s.id), passed=is_passing(values.get(s.id)))
            for s in self.enrollment_repository.find_active_students_by_course(cs.course_id)
        ]

    def save_bulk(self, access: Access, request: BulkGradeRequest) -> int:
        """Registra o corrige las notas de la clase. Las notas enviadas en null no se modifican."""
        if access.scope != PermissionScope.ASSIGNED:
            raise ForbiddenOperationException("Solo el docente de la clase registra las notas")
        cs = self.current_user_service.find_course_subject_in_scope(access, request.course_subject_id)
        enrolled = {s.id for s in self.enrollment_repository.find_active_students_by_course(cs.course_id)}
        saved = 0
        for item in request.items:
            if item.student_id not in enrolled:
                raise InvalidRequestException(f"El estudiante {item.student_id} no está matriculado en este curso")
            if item.value is None:
                continue
            value = Decimal(item.value).quantize(Decimal("0.1"))
            existing = self.grade_repository.find_one(item.student_id, cs.id, request.period)
            if existing is not None:
                existing.value, existing.estado = value, True
            else:
                self.grade_repository.add(Grade(student_id=item.student_id, course_subject_id=cs.id,
                                                period=request.period, value=value))
            saved += 1
        self.grade_repository.commit()
        return saved

    def get_my_grades(self, current_user: User, period: Optional[Period]) -> List[GradeResponse]:
        student = self.current_user_service.require_student(current_user)
        grades = sorted(self.grade_repository.find_by_student(student.id, period),
                        key=lambda g: (g.course_subject.subject.name, _PERIOD_ORDER[g.period]))
        return [GradeResponse(id=g.id, subject_name=g.course_subject.subject.name, period=g.period, value=g.value,
                              passed=is_passing(g.value)) for g in grades]

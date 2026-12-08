from collections import defaultdict
from decimal import Decimal
from typing import Dict

from fastapi import Depends

from app.config.access import Access
from app.config.grade_scale import PASSING_GRADE, is_passing
from app.dto.response.report_card import ReportCardResponse, ReportCardSubjectResponse
from app.exception import ResourceNotFoundException
from app.model import Period, Student, User
from app.repository.course_repository import CourseRepository
from app.repository.course_subject_repository import CourseSubjectRepository
from app.repository.grade_repository import GradeRepository
from app.repository.student_repository import StudentRepository
from app.service.current_user_service import CurrentUserService


def _average(values) -> Decimal | None:
    values = [Decimal(v) for v in values if v is not None]
    return (sum(values) / len(values)).quantize(Decimal("0.1")) if values else None


class ReportCardService:
    """Boletín del año: notas de los 4 periodos por materia, promedio de cada materia y promedio general."""

    def __init__(
        self,
        grade_repository: GradeRepository = Depends(),
        course_subject_repository: CourseSubjectRepository = Depends(),
        course_repository: CourseRepository = Depends(),
        student_repository: StudentRepository = Depends(),
        current_user_service: CurrentUserService = Depends(),
    ):
        self.grade_repository = grade_repository
        self.course_subject_repository = course_subject_repository
        self.course_repository = course_repository
        self.student_repository = student_repository
        self.current_user_service = current_user_service

    def build(self, student: Student) -> ReportCardResponse:
        course_id = self.current_user_service.get_current_course_id(student.id)
        course = self.course_repository.find_active_by_id(course_id) if course_id else None
        by_subject: Dict[str, Dict[Period, Decimal]] = defaultdict(dict)
        if course_id:   # todas las materias del curso aparecen, aunque todavía no tengan notas
            for cs in self.course_subject_repository.find_all_active(course_id=course_id):
                by_subject[cs.subject.name]
        for g in self.grade_repository.find_by_student(student.id):
            by_subject[g.course_subject.subject.name][g.period] = g.value
        subjects = []
        for name in sorted(by_subject):
            p = by_subject[name]
            avg = _average(p.values())
            subjects.append(ReportCardSubjectResponse(
                subject_name=name, period_1=p.get(Period.PERIOD_1), period_2=p.get(Period.PERIOD_2),
                period_3=p.get(Period.PERIOD_3), period_4=p.get(Period.PERIOD_4), average=avg, passed=is_passing(avg)))
        return ReportCardResponse(
            student_id=student.id, student_name=student.user.full_name, student_document=student.user.document,
            course_name=course.name if course else None, passing_grade=PASSING_GRADE, subjects=subjects,
            general_average=_average(s.average for s in subjects),
        )

    def get_my_report_card(self, current_user: User) -> ReportCardResponse:
        return self.build(self.current_user_service.require_student(current_user))

    def get_report_card_by_student(self, access: Access, student_id: int) -> ReportCardResponse:
        student = self.student_repository.find_active_by_id(student_id)
        if student is None:
            raise ResourceNotFoundException(f"Estudiante con id {student_id} no encontrado")
        self.current_user_service.ensure_student_in_scope(access, student_id)
        return self.build(student)

from datetime import date
from typing import List, Optional

from fastapi import Depends

from app.config.access import Access
from app.dto.request.attendance import BulkAttendanceRequest
from app.dto.response.attendance import AttendanceResponse, AttendanceSheetRowResponse
from app.exception import ForbiddenOperationException, InvalidRequestException
from app.model import Attendance, DayOfWeek, PermissionScope, User
from app.repository.attendance_repository import AttendanceRepository
from app.repository.enrollment_repository import EnrollmentRepository
from app.repository.schedule_repository import ScheduleRepository
from app.service.current_user_service import CurrentUserService


class AttendanceService:

    def __init__(
        self,
        attendance_repository: AttendanceRepository = Depends(),
        enrollment_repository: EnrollmentRepository = Depends(),
        schedule_repository: ScheduleRepository = Depends(),
        current_user_service: CurrentUserService = Depends(),
    ):
        self.attendance_repository = attendance_repository
        self.enrollment_repository = enrollment_repository
        self.schedule_repository = schedule_repository
        self.current_user_service = current_user_service

    def get_sheet(self, access: Access, course_subject_id: int, day: Optional[date]) -> List[AttendanceSheetRowResponse]:
        """Lista de la clase con el estado de cada estudiante en la fecha (por defecto, hoy)."""
        cs = self.current_user_service.find_course_subject_in_scope(access, course_subject_id)
        day = day or date.today()
        statuses = {a.student_id: a.status for a in self.attendance_repository.find_by_course_subject_and_date(cs.id, day)}
        return [
            AttendanceSheetRowResponse(student_id=s.id, student_name=s.user.full_name,
                                       student_document=s.user.document, status=statuses.get(s.id))
            for s in self.enrollment_repository.find_active_students_by_course(cs.course_id)
        ]

    def save_bulk(self, access: Access, request: BulkAttendanceRequest) -> int:
        """Guarda la asistencia de la clase. Si ya existía para esa fecha, se actualiza."""
        if access.scope != PermissionScope.ASSIGNED:
            raise ForbiddenOperationException("Solo el docente de la clase registra la asistencia")
        cs = self.current_user_service.find_course_subject_in_scope(access, request.course_subject_id)
        if request.date > date.today():
            raise InvalidRequestException("No se puede registrar asistencia de una fecha futura")
        # Solo se toma asistencia los días en que la clase tiene horario
        day = DayOfWeek.from_date(request.date)
        if day is None:
            raise InvalidRequestException("No se puede tomar asistencia un sábado o domingo")
        if day not in self.schedule_repository.find_days_by_course_subject(cs.id):
            raise InvalidRequestException(
                f"{cs.subject.name} de {cs.course.name} no tiene clase el {day.label}. "
                "Solo se puede tomar asistencia los días que la clase tiene horario")
        enrolled = {s.id for s in self.enrollment_repository.find_active_students_by_course(cs.course_id)}
        for item in request.items:
            if item.student_id not in enrolled:
                raise InvalidRequestException(f"El estudiante {item.student_id} no está matriculado en este curso")
            existing = self.attendance_repository.find_one(item.student_id, cs.id, request.date)
            if existing is not None:
                existing.status, existing.estado = item.status, True
            else:
                self.attendance_repository.add(Attendance(student_id=item.student_id, course_subject_id=cs.id,
                                                          date=request.date, status=item.status))
        self.attendance_repository.commit()
        return len(request.items)

    def get_my_attendance(self, current_user: User, subject_id: Optional[int]) -> List[AttendanceResponse]:
        student = self.current_user_service.require_student(current_user)
        return [
            AttendanceResponse(id=a.id, date=a.date, subject_name=a.course_subject.subject.name, status=a.status)
            for a in self.attendance_repository.find_by_student(student.id, subject_id)
        ]

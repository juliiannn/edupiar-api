from typing import List, Optional

from fastapi import Depends

from app.dto.request.schedule import CreateScheduleRequest
from app.dto.response.schedule import ScheduleResponse
from app.exception import DuplicateResourceException, InvalidRequestException, ResourceNotFoundException
from app.model import DayOfWeek, Schedule, User, UserRole
from app.repository.schedule_repository import ScheduleRepository
from app.service.course_subject_service import CourseSubjectService
from app.service.current_user_service import CurrentUserService

_DAY_ORDER = {d: i for i, d in enumerate(DayOfWeek)}


class ScheduleService:

    def __init__(
        self,
        schedule_repository: ScheduleRepository = Depends(),
        course_subject_service: CourseSubjectService = Depends(),
        current_user_service: CurrentUserService = Depends(),
    ):
        self.schedule_repository = schedule_repository
        self.course_subject_service = course_subject_service
        self.current_user_service = current_user_service

    @staticmethod
    def to_response(s: Schedule) -> ScheduleResponse:
        cs = s.course_subject
        return ScheduleResponse(
            id=s.id, course_subject_id=cs.id, day_of_week=s.day_of_week, start_time=s.start_time,
            end_time=s.end_time, subject_name=cs.subject.name, course_name=cs.course.name,
            teacher_name=cs.teacher.user.full_name,
        )

    def _sorted(self, schedules: List[Schedule]) -> List[ScheduleResponse]:
        schedules = sorted(schedules, key=lambda s: (_DAY_ORDER[s.day_of_week], s.start_time))
        return [self.to_response(s) for s in schedules]

    def find_or_404(self, schedule_id: int) -> Schedule:
        schedule = self.schedule_repository.find_active_by_id(schedule_id)
        if schedule is None:
            raise ResourceNotFoundException(f"Horario con id {schedule_id} no encontrado")
        return schedule

    def get_schedules(self, course_id: Optional[int], teacher_id: Optional[int]) -> List[ScheduleResponse]:
        return self._sorted(self.schedule_repository.find_all_active(course_id, teacher_id))

    def get_my_schedule(self, current_user: User, day: Optional[DayOfWeek]) -> List[ScheduleResponse]:
        """Docente: las clases que dicta. Estudiante: las clases de su curso."""
        if current_user.role == UserRole.TEACHER:
            teacher = self.current_user_service.require_teacher(current_user)
            return self._sorted(self.schedule_repository.find_all_active(teacher_id=teacher.id, day=day))
        student = self.current_user_service.require_student(current_user)
        course_id = self.current_user_service.get_current_course_id(student.id)
        if course_id is None:
            return []
        return self._sorted(self.schedule_repository.find_all_active(course_id=course_id, day=day))

    def _validate(self, request: CreateScheduleRequest, exclude_id: Optional[int] = None) -> None:
        if request.end_time <= request.start_time:
            raise InvalidRequestException("La hora de fin debe ser posterior a la hora de inicio")
        cs = self.course_subject_service.find_or_404(request.course_subject_id)
        overlap = self.schedule_repository.find_overlap(cs.course_id, cs.teacher_id, request.day_of_week,
                                                        request.start_time, request.end_time, exclude_id)
        if overlap is not None:
            o = overlap.course_subject
            raise DuplicateResourceException(
                f"Se cruza con {o.subject.name} de {o.course.name} "
                f"({overlap.start_time:%H:%M}-{overlap.end_time:%H:%M})")

    def create_schedule(self, request: CreateScheduleRequest) -> ScheduleResponse:
        self._validate(request)
        schedule = Schedule(course_subject_id=request.course_subject_id, day_of_week=request.day_of_week,
                            start_time=request.start_time, end_time=request.end_time)
        return self.to_response(self.schedule_repository.save(schedule))

    def update_schedule(self, schedule_id: int, request: CreateScheduleRequest) -> ScheduleResponse:
        schedule = self.find_or_404(schedule_id)
        self._validate(request, exclude_id=schedule.id)
        schedule.course_subject_id, schedule.day_of_week = request.course_subject_id, request.day_of_week
        schedule.start_time, schedule.end_time = request.start_time, request.end_time
        self.schedule_repository.commit()
        self.schedule_repository.refresh(schedule)
        return self.to_response(schedule)

    def deactivate_schedule(self, schedule_id: int) -> ScheduleResponse:
        schedule = self.find_or_404(schedule_id)
        schedule.estado = False
        self.schedule_repository.commit()
        self.schedule_repository.refresh(schedule)
        return self.to_response(schedule)

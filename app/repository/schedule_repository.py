from datetime import time
from typing import List, Optional

from sqlalchemy import or_

from app.model import CourseSubject, DayOfWeek, Schedule
from app.repository.base_repository import BaseRepository


class ScheduleRepository(BaseRepository):

    def find_active_by_id(self, schedule_id: int) -> Optional[Schedule]:
        return self.db.query(Schedule).filter(Schedule.id == schedule_id, Schedule.estado.is_(True)).first()

    def find_all_active(self, course_id: Optional[int] = None, teacher_id: Optional[int] = None,
                        day: Optional[DayOfWeek] = None) -> List[Schedule]:
        query = self.db.query(Schedule).join(CourseSubject).filter(
            Schedule.estado.is_(True), CourseSubject.estado.is_(True))
        if course_id:
            query = query.filter(CourseSubject.course_id == course_id)
        if teacher_id:
            query = query.filter(CourseSubject.teacher_id == teacher_id)
        if day:
            query = query.filter(Schedule.day_of_week == day)
        return query.all()

    def find_days_by_course_subject(self, course_subject_id: int) -> set[DayOfWeek]:
        """Días de la semana en que la clase tiene horario."""
        rows = self.db.query(Schedule.day_of_week).filter(
            Schedule.course_subject_id == course_subject_id, Schedule.estado.is_(True)
        ).all()
        return {r[0] for r in rows}

    def find_overlap(self, course_id: int, teacher_id: int, day: DayOfWeek, start: time, end: time,
                     exclude_id: Optional[int] = None) -> Optional[Schedule]:
        """Clase que se cruza en el mismo día y hora para el mismo curso o el mismo docente."""
        query = self.db.query(Schedule).join(CourseSubject).filter(
            Schedule.estado.is_(True), CourseSubject.estado.is_(True), Schedule.day_of_week == day,
            Schedule.start_time < end, Schedule.end_time > start,
            or_(CourseSubject.course_id == course_id, CourseSubject.teacher_id == teacher_id),
        )
        if exclude_id:
            query = query.filter(Schedule.id != exclude_id)
        return query.first()

from datetime import date
from typing import List, Optional

from app.model import Attendance, CourseSubject
from app.repository.base_repository import BaseRepository


class AttendanceRepository(BaseRepository):

    def find_by_course_subject_and_date(self, course_subject_id: int, day: date) -> List[Attendance]:
        return self.db.query(Attendance).filter(
            Attendance.course_subject_id == course_subject_id, Attendance.date == day, Attendance.estado.is_(True)
        ).all()

    def find_one(self, student_id: int, course_subject_id: int, day: date) -> Optional[Attendance]:
        return self.db.query(Attendance).filter(
            Attendance.student_id == student_id, Attendance.course_subject_id == course_subject_id,
            Attendance.date == day,
        ).first()

    def find_by_student(self, student_id: int, subject_id: Optional[int] = None) -> List[Attendance]:
        query = self.db.query(Attendance).join(CourseSubject).filter(
            Attendance.student_id == student_id, Attendance.estado.is_(True))
        if subject_id:
            query = query.filter(CourseSubject.subject_id == subject_id)
        return query.order_by(Attendance.date.desc()).all()

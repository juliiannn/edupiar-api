from typing import List, Optional

from app.model import Grade, Period
from app.repository.base_repository import BaseRepository


class GradeRepository(BaseRepository):

    def find_by_course_subject_and_period(self, course_subject_id: int, period: Period) -> List[Grade]:
        return self.db.query(Grade).filter(
            Grade.course_subject_id == course_subject_id, Grade.period == period, Grade.estado.is_(True)
        ).all()

    def find_one(self, student_id: int, course_subject_id: int, period: Period) -> Optional[Grade]:
        return self.db.query(Grade).filter(
            Grade.student_id == student_id, Grade.course_subject_id == course_subject_id, Grade.period == period
        ).first()

    def find_by_student(self, student_id: int, period: Optional[Period] = None) -> List[Grade]:
        query = self.db.query(Grade).filter(Grade.student_id == student_id, Grade.estado.is_(True))
        if period:
            query = query.filter(Grade.period == period)
        return query.all()

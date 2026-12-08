from typing import List, Optional

from app.model import Assignment, CourseSubject
from app.repository.base_repository import BaseRepository


class AssignmentRepository(BaseRepository):

    def find_active_by_id(self, assignment_id: int) -> Optional[Assignment]:
        return self.db.query(Assignment).filter(Assignment.id == assignment_id, Assignment.estado.is_(True)).first()

    def find_all_active(self, course_subject_id: Optional[int] = None, teacher_id: Optional[int] = None,
                        course_id: Optional[int] = None) -> List[Assignment]:
        query = self.db.query(Assignment).join(CourseSubject).filter(
            Assignment.estado.is_(True), CourseSubject.estado.is_(True))
        if course_subject_id:
            query = query.filter(Assignment.course_subject_id == course_subject_id)
        if teacher_id:
            query = query.filter(CourseSubject.teacher_id == teacher_id)
        if course_id:
            query = query.filter(CourseSubject.course_id == course_id)
        return query.order_by(Assignment.due_date.desc(), Assignment.id.desc()).all()

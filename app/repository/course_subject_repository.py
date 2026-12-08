from typing import List, Optional

from app.model import Course, CourseSubject, Enrollment, EnrollmentStatus, Subject
from app.repository.base_repository import BaseRepository


class CourseSubjectRepository(BaseRepository):

    def find_active_by_id(self, course_subject_id: int) -> Optional[CourseSubject]:
        return self.db.query(CourseSubject).filter(
            CourseSubject.id == course_subject_id, CourseSubject.estado.is_(True)
        ).first()

    def find_by_course_and_subject(self, course_id: int, subject_id: int) -> Optional[CourseSubject]:
        return self.db.query(CourseSubject).filter(
            CourseSubject.course_id == course_id, CourseSubject.subject_id == subject_id
        ).first()

    def find_all_active(self, course_id: Optional[int] = None, teacher_id: Optional[int] = None) -> List[CourseSubject]:
        query = self.db.query(CourseSubject).join(Course).join(Subject).filter(CourseSubject.estado.is_(True))
        if course_id:
            query = query.filter(CourseSubject.course_id == course_id)
        if teacher_id:
            query = query.filter(CourseSubject.teacher_id == teacher_id)
        return query.order_by(Course.grade, Course.name, Subject.name).all()

    def find_course_ids_by_teacher(self, teacher_id: int) -> set[int]:
        rows = self.db.query(CourseSubject.course_id).filter(
            CourseSubject.teacher_id == teacher_id, CourseSubject.estado.is_(True)
        ).all()
        return {r[0] for r in rows}

    def exists_active_by_id_and_teacher(self, course_subject_id: int, teacher_id: int) -> bool:
        return self.db.query(CourseSubject).filter(
            CourseSubject.id == course_subject_id, CourseSubject.teacher_id == teacher_id,
            CourseSubject.estado.is_(True),
        ).first() is not None

    def teacher_teaches_student(self, teacher_id: int, student_id: int) -> bool:
        """True si el estudiante está matriculado en un curso donde el docente dicta alguna materia."""
        return (
            self.db.query(CourseSubject).join(Enrollment, Enrollment.course_id == CourseSubject.course_id)
            .filter(CourseSubject.teacher_id == teacher_id, CourseSubject.estado.is_(True),
                    Enrollment.student_id == student_id, Enrollment.status == EnrollmentStatus.ACTIVE,
                    Enrollment.estado.is_(True))
            .first() is not None
        )

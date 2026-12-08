from typing import List, Optional

from app.model import Enrollment, EnrollmentStatus, Student, User
from app.repository.base_repository import BaseRepository


class EnrollmentRepository(BaseRepository):

    def find_active_by_id(self, enrollment_id: int) -> Optional[Enrollment]:
        return self.db.query(Enrollment).filter(Enrollment.id == enrollment_id, Enrollment.estado.is_(True)).first()

    def find_current_by_student(self, student_id: int) -> Optional[Enrollment]:
        """Matrícula activa del estudiante (un estudiante está en un solo curso a la vez)."""
        return (
            self.db.query(Enrollment)
            .filter(Enrollment.student_id == student_id, Enrollment.status == EnrollmentStatus.ACTIVE,
                    Enrollment.estado.is_(True))
            .order_by(Enrollment.id.desc()).first()
        )

    def find_all(self, course_id: Optional[int], include_cancelled: bool) -> List[Enrollment]:
        query = (self.db.query(Enrollment).join(Student, Student.id == Enrollment.student_id)
                 .join(User, User.id == Student.user_id).filter(Enrollment.estado.is_(True)))
        if course_id:
            query = query.filter(Enrollment.course_id == course_id)
        if not include_cancelled:
            query = query.filter(Enrollment.status == EnrollmentStatus.ACTIVE)
        return query.order_by(User.full_name).all()

    def find_active_students_by_course(self, course_id: int) -> List[Student]:
        return (
            self.db.query(Student).join(Enrollment, Enrollment.student_id == Student.id)
            .join(User, User.id == Student.user_id)
            .filter(Enrollment.course_id == course_id, Enrollment.status == EnrollmentStatus.ACTIVE,
                    Enrollment.estado.is_(True), Student.estado.is_(True), User.estado.is_(True))
            .order_by(User.full_name).all()
        )

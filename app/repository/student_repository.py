from typing import Optional

from app.model import Student
from app.repository.base_repository import BaseRepository


class StudentRepository(BaseRepository):

    def find_active_by_id(self, student_id: int) -> Optional[Student]:
        return self.db.query(Student).filter(Student.id == student_id, Student.estado.is_(True)).first()

    def find_active_by_user_id(self, user_id: int) -> Optional[Student]:
        return self.db.query(Student).filter(Student.user_id == user_id, Student.estado.is_(True)).first()

    def find_by_user_id(self, user_id: int) -> Optional[Student]:
        """Incluye los inactivos (para reactivarlos junto con su usuario)."""
        return self.db.query(Student).filter(Student.user_id == user_id).first()

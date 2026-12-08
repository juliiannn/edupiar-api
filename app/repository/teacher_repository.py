from typing import Optional

from app.model import Teacher
from app.repository.base_repository import BaseRepository


class TeacherRepository(BaseRepository):

    def find_active_by_id(self, teacher_id: int) -> Optional[Teacher]:
        return self.db.query(Teacher).filter(Teacher.id == teacher_id, Teacher.estado.is_(True)).first()

    def find_active_by_user_id(self, user_id: int) -> Optional[Teacher]:
        return self.db.query(Teacher).filter(Teacher.user_id == user_id, Teacher.estado.is_(True)).first()

    def find_by_user_id(self, user_id: int) -> Optional[Teacher]:
        """Incluye los inactivos (para reactivarlos junto con su usuario)."""
        return self.db.query(Teacher).filter(Teacher.user_id == user_id).first()

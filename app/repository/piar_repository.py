from typing import List, Optional

from app.model import Piar, Student, User
from app.repository.base_repository import BaseRepository


class PiarRepository(BaseRepository):

    def find_by_id(self, piar_id: int) -> Optional[Piar]:
        return self.db.query(Piar).filter(Piar.id == piar_id).first()

    def find_all(self, school_year: Optional[int], special_need_id: Optional[int], include_inactive: bool) -> List[Piar]:
        query = self.db.query(Piar).join(Student, Student.id == Piar.student_id).join(User, User.id == Student.user_id)
        if school_year:
            query = query.filter(Piar.school_year == school_year)
        if special_need_id:
            query = query.filter(Piar.special_need_id == special_need_id)
        if not include_inactive:
            query = query.filter(Piar.estado.is_(True))
        return query.order_by(Piar.school_year.desc(), User.full_name).all()

    def find_current_by_student(self, student_id: int) -> Optional[Piar]:
        return self.db.query(Piar).filter(Piar.student_id == student_id, Piar.estado.is_(True)) \
            .order_by(Piar.school_year.desc()).first()

    def exists_by_student_and_year(self, student_id: int, school_year: int) -> bool:
        return self.db.query(Piar).filter(Piar.student_id == student_id, Piar.school_year == school_year).first() is not None

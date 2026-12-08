from typing import List, Optional

from app.model import Course
from app.repository.base_repository import BaseRepository


class CourseRepository(BaseRepository):

    def find_active_by_id(self, course_id: int) -> Optional[Course]:
        return self.db.query(Course).filter(Course.id == course_id, Course.estado.is_(True)).first()

    def find_all(self, school_year: Optional[int], include_inactive: bool) -> List[Course]:
        query = self.db.query(Course)
        if school_year:
            query = query.filter(Course.school_year == school_year)
        if not include_inactive:
            query = query.filter(Course.estado.is_(True))
        return query.order_by(Course.school_year.desc(), Course.grade, Course.name).all()

    def exists_by_name_and_year(self, name: str, school_year: int, exclude_id: int | None = None) -> bool:
        query = self.db.query(Course).filter(Course.name == name, Course.school_year == school_year)
        if exclude_id:
            query = query.filter(Course.id != exclude_id)
        return query.first() is not None

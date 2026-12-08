from typing import List, Optional

from sqlalchemy import func

from app.model import Subject
from app.repository.base_repository import BaseRepository


class SubjectRepository(BaseRepository):

    def find_active_by_id(self, subject_id: int) -> Optional[Subject]:
        return self.db.query(Subject).filter(Subject.id == subject_id, Subject.estado.is_(True)).first()

    def find_all(self, include_inactive: bool) -> List[Subject]:
        query = self.db.query(Subject)
        if not include_inactive:
            query = query.filter(Subject.estado.is_(True))
        return query.order_by(Subject.name).all()

    def exists_by_name(self, name: str, exclude_id: int | None = None) -> bool:
        query = self.db.query(Subject).filter(func.lower(Subject.name) == name.lower())
        if exclude_id:
            query = query.filter(Subject.id != exclude_id)
        return query.first() is not None

from typing import List, Optional

from sqlalchemy import func

from app.model import SpecialNeed
from app.repository.base_repository import BaseRepository


class SpecialNeedRepository(BaseRepository):

    def find_active_by_id(self, special_need_id: int) -> Optional[SpecialNeed]:
        return self.db.query(SpecialNeed).filter(SpecialNeed.id == special_need_id, SpecialNeed.estado.is_(True)).first()

    def find_by_id(self, special_need_id: int) -> Optional[SpecialNeed]:
        return self.db.query(SpecialNeed).filter(SpecialNeed.id == special_need_id).first()

    def find_all(self, include_inactive: bool) -> List[SpecialNeed]:
        query = self.db.query(SpecialNeed)
        if not include_inactive:
            query = query.filter(SpecialNeed.estado.is_(True))
        return query.order_by(SpecialNeed.nombre).all()

    def exists_by_name(self, nombre: str, exclude_id: int | None = None) -> bool:
        query = self.db.query(SpecialNeed).filter(func.lower(SpecialNeed.nombre) == nombre.lower())
        if exclude_id:
            query = query.filter(SpecialNeed.id != exclude_id)
        return query.first() is not None

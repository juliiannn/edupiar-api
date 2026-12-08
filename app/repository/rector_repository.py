from typing import Optional

from app.model import Rector
from app.repository.base_repository import BaseRepository


class RectorRepository(BaseRepository):

    def find_active_by_id(self, rector_id: int) -> Optional[Rector]:
        return self.db.query(Rector).filter(Rector.id == rector_id, Rector.estado.is_(True)).first()

    def find_active_by_user_id(self, user_id: int) -> Optional[Rector]:
        return self.db.query(Rector).filter(Rector.user_id == user_id, Rector.estado.is_(True)).first()

    def find_by_user_id(self, user_id: int) -> Optional[Rector]:
        """Incluye los inactivos (para reactivarlos junto con su usuario)."""
        return self.db.query(Rector).filter(Rector.user_id == user_id).first()

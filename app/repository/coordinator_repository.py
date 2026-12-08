from typing import Optional

from app.model import Coordinator
from app.repository.base_repository import BaseRepository


class CoordinatorRepository(BaseRepository):

    def find_active_by_id(self, coordinator_id: int) -> Optional[Coordinator]:
        return self.db.query(Coordinator).filter(Coordinator.id == coordinator_id, Coordinator.estado.is_(True)).first()

    def find_active_by_user_id(self, user_id: int) -> Optional[Coordinator]:
        return self.db.query(Coordinator).filter(Coordinator.user_id == user_id, Coordinator.estado.is_(True)).first()

    def find_by_user_id(self, user_id: int) -> Optional[Coordinator]:
        """Incluye los inactivos (para reactivarlos junto con su usuario)."""
        return self.db.query(Coordinator).filter(Coordinator.user_id == user_id).first()

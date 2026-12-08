from typing import Optional

from app.model import Role
from app.repository.base_repository import BaseRepository


class RoleRepository(BaseRepository):

    def find_active_by_name(self, nombre: str) -> Optional[Role]:
        return self.db.query(Role).filter(Role.nombre == nombre, Role.estado.is_(True)).first()

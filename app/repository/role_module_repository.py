from typing import List, Optional

from app.model import Module, RoleModule
from app.repository.base_repository import BaseRepository


class RoleModuleRepository(BaseRepository):

    def find_permission(self, role_id: int, module_name: str) -> Optional[RoleModule]:
        return (
            self.db.query(RoleModule).join(Module)
            .filter(RoleModule.role_id == role_id, Module.nombre == module_name,
                    RoleModule.estado.is_(True), Module.estado.is_(True))
            .first()
        )

    def find_active_by_role(self, role_id: int) -> List[RoleModule]:
        return (
            self.db.query(RoleModule).join(Module)
            .filter(RoleModule.role_id == role_id, RoleModule.estado.is_(True), Module.estado.is_(True),
                    RoleModule.puede_ver.is_(True))
            .order_by(Module.id).all()
        )

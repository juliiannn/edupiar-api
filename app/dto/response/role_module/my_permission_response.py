from app.dto.camel_model import CamelModel
from app.model import PermissionScope


class MyPermissionResponse(CamelModel):
    modulo: str
    ruta: str
    puede_ver: bool
    puede_crear: bool
    puede_editar: bool
    puede_eliminar: bool
    alcance: PermissionScope

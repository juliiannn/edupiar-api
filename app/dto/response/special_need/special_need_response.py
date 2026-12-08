from typing import Optional

from app.dto.camel_model import CamelModel


class SpecialNeedResponse(CamelModel):
    id: int
    nombre: str
    descripcion: Optional[str] = None
    estado: bool

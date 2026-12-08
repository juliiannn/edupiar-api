from typing import Optional

from pydantic import field_validator

from app.dto.camel_model import CamelModel
from app.dto.validators import validate_not_blank


class CreateSpecialNeedRequest(CamelModel):
    nombre: str
    descripcion: Optional[str] = None

    @field_validator("nombre")
    @classmethod
    def _not_blank(cls, v: str) -> str:
        return validate_not_blank(v)

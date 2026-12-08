from pydantic import field_validator

from app.dto.camel_model import CamelModel
from app.dto.validators import validate_not_blank


class CreateAnnouncementRequest(CamelModel):
    titulo: str
    contenido: str

    @field_validator("titulo", "contenido")
    @classmethod
    def _not_blank(cls, v: str) -> str:
        return validate_not_blank(v)

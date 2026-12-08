from pydantic import field_validator

from app.dto.camel_model import CamelModel
from app.dto.validators import validate_not_blank


class UpdatePiarRequest(CamelModel):
    special_need_id: int
    observaciones: str

    @field_validator("observaciones")
    @classmethod
    def _not_blank(cls, v: str) -> str:
        return validate_not_blank(v)

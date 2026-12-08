from pydantic import field_validator

from app.dto.camel_model import CamelModel
from app.dto.validators import validate_not_blank


class CreateSubjectRequest(CamelModel):
    name: str

    @field_validator("name")
    @classmethod
    def _not_blank(cls, v: str) -> str:
        return validate_not_blank(v)

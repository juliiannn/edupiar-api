from pydantic import Field, field_validator

from app.dto.camel_model import CamelModel
from app.dto.validators import validate_not_blank


class CreateSubmissionRequest(CamelModel):
    assignment_id: int
    contenido: str = Field(max_length=5000)

    @field_validator("contenido")
    @classmethod
    def _not_blank(cls, v: str) -> str:
        return validate_not_blank(v)

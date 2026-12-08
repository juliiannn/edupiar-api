from pydantic import Field, field_validator

from app.dto.camel_model import CamelModel
from app.dto.validators import validate_not_blank


class CreatePiarRequest(CamelModel):
    student_id: int
    special_need_id: int
    school_year: int = Field(ge=2020, le=2100)
    observaciones: str   # necesidades educativas y diagnóstico

    @field_validator("observaciones")
    @classmethod
    def _not_blank(cls, v: str) -> str:
        return validate_not_blank(v)

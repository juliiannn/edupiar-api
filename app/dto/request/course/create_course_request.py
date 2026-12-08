from pydantic import Field, field_validator

from app.dto.camel_model import CamelModel
from app.dto.validators import validate_not_blank


class CreateCourseRequest(CamelModel):
    name: str
    grade: str
    school_year: int = Field(ge=2020, le=2100)

    @field_validator("name", "grade")
    @classmethod
    def _not_blank(cls, v: str) -> str:
        return validate_not_blank(v)

from datetime import date

from pydantic import field_validator

from app.dto.camel_model import CamelModel
from app.dto.validators import validate_not_blank


class CreateAssignmentRequest(CamelModel):
    course_subject_id: int
    title: str
    description: str
    due_date: date

    @field_validator("title", "description")
    @classmethod
    def _not_blank(cls, v: str) -> str:
        return validate_not_blank(v)

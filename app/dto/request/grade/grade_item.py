from decimal import Decimal
from typing import Optional

from pydantic import field_validator

from app.dto.camel_model import CamelModel
from app.dto.validators import validate_grade_value


class GradeItem(CamelModel):
    student_id: int
    value: Optional[Decimal] = None   # null = no se modifica

    @field_validator("value")
    @classmethod
    def _range(cls, v):
        return validate_grade_value(v)

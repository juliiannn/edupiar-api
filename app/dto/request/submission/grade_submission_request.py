from decimal import Decimal

from pydantic import field_validator

from app.dto.camel_model import CamelModel
from app.dto.validators import validate_grade_value, validate_not_blank


class GradeSubmissionRequest(CamelModel):
    nota: Decimal
    retroalimentacion: str

    @field_validator("nota")
    @classmethod
    def _range(cls, v):
        return validate_grade_value(v)

    @field_validator("retroalimentacion")
    @classmethod
    def _not_blank(cls, v: str) -> str:
        return validate_not_blank(v)

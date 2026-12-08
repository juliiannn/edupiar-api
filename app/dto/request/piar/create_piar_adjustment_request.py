from typing import Optional

from pydantic import field_validator

from app.dto.camel_model import CamelModel
from app.dto.validators import validate_not_blank


class CreatePiarAdjustmentRequest(CamelModel):
    piar_id: int
    course_subject_id: Optional[int] = None   # null = ajuste general
    descripcion: str

    @field_validator("descripcion")
    @classmethod
    def _not_blank(cls, v: str) -> str:
        return validate_not_blank(v)

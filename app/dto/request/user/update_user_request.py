from typing import Optional

from pydantic import EmailStr, field_validator

from app.dto.camel_model import CamelModel
from app.dto.validators import validate_not_blank


class UpdateUserRequest(CamelModel):
    email: EmailStr
    full_name: str
    phone: Optional[str] = None
    guardian_name: Optional[str] = None    # acudiente (solo estudiantes)
    guardian_phone: Optional[str] = None

    @field_validator("full_name")
    @classmethod
    def _name(cls, v: str) -> str:
        return validate_not_blank(v)

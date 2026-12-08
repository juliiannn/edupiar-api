from typing import Optional

from pydantic import EmailStr, field_validator

from app.dto.camel_model import CamelModel
from app.dto.validators import validate_document_format, validate_not_blank
from app.model import UserRole


class CreateUserRequest(CamelModel):
    document: str
    email: EmailStr
    full_name: str
    phone: Optional[str] = None
    guardian_name: Optional[str] = None    # acudiente (solo estudiantes)
    guardian_phone: Optional[str] = None
    role: UserRole

    @field_validator("document")
    @classmethod
    def _document(cls, v: str) -> str:
        return validate_document_format(v)

    @field_validator("full_name")
    @classmethod
    def _name(cls, v: str) -> str:
        return validate_not_blank(v)

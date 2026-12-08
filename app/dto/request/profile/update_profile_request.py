from pydantic import field_validator

from app.dto.camel_model import CamelModel


class UpdateProfileRequest(CamelModel):
    phone: str

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        v = v.strip()
        if not v.isdigit() or not (7 <= len(v) <= 15):
            raise ValueError("El teléfono debe tener entre 7 y 15 dígitos")
        return v

from typing import Optional

from app.dto.camel_model import CamelModel
from app.model import UserRole


class ProfileResponse(CamelModel):
    id: int
    document: str
    email: str
    full_name: str
    phone: Optional[str] = None
    role: UserRole
    course_name: Optional[str] = None      # solo estudiantes
    guardian_name: Optional[str] = None    # solo estudiantes
    guardian_phone: Optional[str] = None   # solo estudiantes

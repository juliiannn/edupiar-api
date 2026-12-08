from datetime import datetime
from typing import Optional

from app.dto.camel_model import CamelModel
from app.model import UserRole


class UserResponse(CamelModel):
    id: int
    document: str
    email: str
    full_name: str
    phone: Optional[str] = None
    role: UserRole
    student_id: Optional[int] = None       # id del perfil de estudiante (para matrículas, notas, PIAR...)
    teacher_id: Optional[int] = None       # id del perfil de docente (para asignaciones)
    guardian_name: Optional[str] = None
    guardian_phone: Optional[str] = None
    must_change_password: bool
    estado: bool
    creado: Optional[datetime] = None

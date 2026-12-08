from datetime import datetime
from decimal import Decimal
from typing import Optional

from app.dto.camel_model import CamelModel


class SubmissionResponse(CamelModel):
    id: int
    assignment_id: int
    assignment_title: str
    student_id: int
    student_name: str
    contenido: str
    nota: Optional[Decimal] = None
    retroalimentacion: Optional[str] = None
    calificado: bool
    calificado_por_nombre: Optional[str] = None
    fecha_calificacion: Optional[datetime] = None
    creado: Optional[datetime] = None
    actualizado: Optional[datetime] = None

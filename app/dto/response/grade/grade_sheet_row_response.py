from decimal import Decimal
from typing import Optional

from app.dto.camel_model import CamelModel


class GradeSheetRowResponse(CamelModel):
    """Fila de la planilla de notas: el estudiante y su nota en el periodo (null = sin nota)."""
    student_id: int
    student_name: str
    student_document: str
    value: Optional[Decimal] = None
    passed: Optional[bool] = None

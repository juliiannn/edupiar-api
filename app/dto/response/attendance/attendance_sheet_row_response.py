from typing import Optional

from app.dto.camel_model import CamelModel
from app.model import AttendanceStatus


class AttendanceSheetRowResponse(CamelModel):
    """Fila de la lista de asistencia: el estudiante y su estado en la fecha (null = sin registrar)."""
    student_id: int
    student_name: str
    student_document: str
    status: Optional[AttendanceStatus] = None

from datetime import date

from app.dto.camel_model import CamelModel
from app.model import AttendanceStatus


class AttendanceResponse(CamelModel):
    id: int
    date: date
    subject_name: str
    status: AttendanceStatus

from datetime import date
from typing import List

from pydantic import Field

from app.dto.camel_model import CamelModel
from app.dto.request.attendance.attendance_item import AttendanceItem


class BulkAttendanceRequest(CamelModel):
    """Asistencia de toda una clase en una fecha."""
    course_subject_id: int
    date: date
    items: List[AttendanceItem] = Field(min_length=1)

from typing import List

from pydantic import Field

from app.dto.camel_model import CamelModel
from app.dto.request.grade.grade_item import GradeItem
from app.model import Period


class BulkGradeRequest(CamelModel):
    """Notas de toda una clase en un periodo."""
    course_subject_id: int
    period: Period
    items: List[GradeItem] = Field(min_length=1)

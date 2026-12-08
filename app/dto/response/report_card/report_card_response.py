from decimal import Decimal
from typing import List, Optional

from app.dto.camel_model import CamelModel
from app.dto.response.report_card.report_card_subject_response import ReportCardSubjectResponse


class ReportCardResponse(CamelModel):
    """Boletín del año: cada materia con sus notas de los 4 periodos, promedio y promedio general."""
    student_id: int
    student_name: str
    student_document: str
    course_name: Optional[str] = None
    passing_grade: float
    subjects: List[ReportCardSubjectResponse]
    general_average: Optional[Decimal] = None

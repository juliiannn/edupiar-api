from decimal import Decimal
from typing import Optional

from app.dto.camel_model import CamelModel


class ReportCardSubjectResponse(CamelModel):
    subject_name: str
    period_1: Optional[Decimal] = None
    period_2: Optional[Decimal] = None
    period_3: Optional[Decimal] = None
    period_4: Optional[Decimal] = None
    average: Optional[Decimal] = None
    passed: Optional[bool] = None

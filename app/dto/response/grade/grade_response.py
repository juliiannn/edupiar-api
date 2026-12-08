from decimal import Decimal

from app.dto.camel_model import CamelModel
from app.model import Period


class GradeResponse(CamelModel):
    id: int
    subject_name: str
    period: Period
    value: Decimal
    passed: bool

from datetime import datetime
from typing import List, Optional

from app.dto.camel_model import CamelModel
from app.dto.response.piar.piar_adjustment_response import PiarAdjustmentResponse
from app.dto.response.piar.piar_goal_response import PiarGoalResponse


class PiarResponse(CamelModel):
    id: int
    student_id: int
    student_name: str
    course_name: Optional[str] = None
    special_need_id: int
    special_need_name: str
    school_year: int
    observaciones: str
    elaborado_por_nombre: str
    goals: List[PiarGoalResponse] = []
    adjustments: List[PiarAdjustmentResponse] = []
    estado: bool
    creado: Optional[datetime] = None

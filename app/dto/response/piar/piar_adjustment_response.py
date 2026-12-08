from typing import Optional

from app.dto.camel_model import CamelModel


class PiarAdjustmentResponse(CamelModel):
    id: int
    piar_id: int
    course_subject_id: Optional[int] = None
    subject_name: str   # "General" si no es de una materia
    descripcion: str

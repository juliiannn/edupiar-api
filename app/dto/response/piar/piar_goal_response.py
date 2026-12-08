from typing import List, Optional

from app.dto.camel_model import CamelModel
from app.dto.response.piar.piar_progress_response import PiarProgressResponse


class PiarGoalResponse(CamelModel):
    id: int
    piar_id: int
    course_subject_id: Optional[int] = None
    subject_name: str   # "General" si no es de una materia
    descripcion: str
    progress: List[PiarProgressResponse] = []

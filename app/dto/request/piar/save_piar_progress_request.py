from typing import Optional

from pydantic import Field

from app.dto.camel_model import CamelModel
from app.model import Period, ProgressLevel


class SavePiarProgressRequest(CamelModel):
    """Registra o corrige el avance de una meta en un periodo."""
    piar_goal_id: int
    period: Period
    nivel: ProgressLevel
    observaciones: Optional[str] = Field(default=None, max_length=500)

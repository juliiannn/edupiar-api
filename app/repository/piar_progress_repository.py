from typing import Optional

from app.model import Period, PiarProgress
from app.repository.base_repository import BaseRepository


class PiarProgressRepository(BaseRepository):

    def find_by_goal_and_period(self, goal_id: int, period: Period) -> Optional[PiarProgress]:
        return self.db.query(PiarProgress).filter(
            PiarProgress.piar_goal_id == goal_id, PiarProgress.period == period
        ).first()

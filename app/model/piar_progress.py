from sqlalchemy import Column, Enum as SqlEnum, ForeignKey, Integer, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from app.config.database import Base
from app.model.audit_mixin import AuditMixin
from app.model.period import Period
from app.model.progress_level import ProgressLevel


class PiarProgress(AuditMixin, Base):
    """Avance de una meta del PIAR en un periodo."""
    __tablename__ = "piar_progress"
    __table_args__ = (UniqueConstraint("piar_goal_id", "period"),)

    id = Column(Integer, primary_key=True, index=True)
    piar_goal_id = Column(Integer, ForeignKey("piar_goals.id"), nullable=False)
    period = Column(SqlEnum(Period), nullable=False)
    nivel = Column(SqlEnum(ProgressLevel), nullable=False, default=ProgressLevel.NOT_STARTED)
    observaciones = Column(Text, nullable=True)
    registrado_por = Column(Integer, ForeignKey("users.id"), nullable=False)

    goal = relationship("PiarGoal", back_populates="progress")
    registrar = relationship("User", lazy="selectin")

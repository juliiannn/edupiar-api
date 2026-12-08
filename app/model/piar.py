from sqlalchemy import Column, ForeignKey, Integer, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from app.config.database import Base
from app.model.audit_mixin import AuditMixin


class Piar(AuditMixin, Base):
    """Plan Individual de Ajustes Razonables de un estudiante para un año escolar."""
    __tablename__ = "piars"
    __table_args__ = (UniqueConstraint("student_id", "school_year"),)

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    special_need_id = Column(Integer, ForeignKey("special_needs.id"), nullable=False)
    school_year = Column(Integer, nullable=False)
    observaciones = Column(Text, nullable=False)   # necesidades educativas y diagnóstico
    elaborado_por = Column(Integer, ForeignKey("users.id"), nullable=False)

    student = relationship("Student", lazy="selectin")
    author = relationship("User", lazy="selectin")
    special_need = relationship("SpecialNeed", lazy="selectin")
    goals = relationship("PiarGoal", back_populates="piar", lazy="selectin", order_by="PiarGoal.id")
    adjustments = relationship("PiarAdjustment", back_populates="piar", lazy="selectin", order_by="PiarAdjustment.id")

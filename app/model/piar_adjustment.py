from sqlalchemy import Column, ForeignKey, Integer, Text
from sqlalchemy.orm import relationship

from app.config.database import Base
from app.model.audit_mixin import AuditMixin


class PiarAdjustment(AuditMixin, Base):
    """Ajuste razonable del PIAR. Sin course_subject_id es un ajuste general."""
    __tablename__ = "piar_adjustments"

    id = Column(Integer, primary_key=True, index=True)
    piar_id = Column(Integer, ForeignKey("piars.id"), nullable=False)
    course_subject_id = Column(Integer, ForeignKey("course_subjects.id"), nullable=True)
    descripcion = Column(Text, nullable=False)

    piar = relationship("Piar", back_populates="adjustments")
    course_subject = relationship("CourseSubject", lazy="selectin")

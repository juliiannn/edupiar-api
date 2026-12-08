from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from app.config.database import Base
from app.model.audit_mixin import AuditMixin


class Submission(AuditMixin, Base):
    """Entrega del estudiante: respuesta en texto, y nota y retroalimentación del docente."""
    __tablename__ = "submissions"
    __table_args__ = (UniqueConstraint("assignment_id", "student_id"),)

    id = Column(Integer, primary_key=True, index=True)
    assignment_id = Column(Integer, ForeignKey("assignments.id"), nullable=False)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    contenido = Column(Text, nullable=False)
    nota = Column(Numeric(3, 1), nullable=True)
    retroalimentacion = Column(Text, nullable=True)
    fecha_calificacion = Column(DateTime, nullable=True)
    calificado_por = Column(Integer, ForeignKey("teachers.id"), nullable=True)

    assignment = relationship("Assignment", lazy="selectin")
    student = relationship("Student", lazy="selectin")
    grader = relationship("Teacher", lazy="selectin")

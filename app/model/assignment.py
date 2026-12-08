from sqlalchemy import Column, Date, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.config.database import Base
from app.model.audit_mixin import AuditMixin


class Assignment(AuditMixin, Base):
    """Actividad (tarea) que el docente publica para una clase."""
    __tablename__ = "assignments"

    id = Column(Integer, primary_key=True, index=True)
    course_subject_id = Column(Integer, ForeignKey("course_subjects.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    due_date = Column(Date, nullable=False)

    course_subject = relationship("CourseSubject", lazy="selectin")

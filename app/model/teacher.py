from sqlalchemy import Column, ForeignKey, Integer
from sqlalchemy.orm import relationship

from app.config.database import Base
from app.model.audit_mixin import AuditMixin


class Teacher(AuditMixin, Base):
    """Perfil de docente."""
    __tablename__ = "teachers"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)

    user = relationship("User", back_populates="teacher_profile", lazy="selectin")
    course_subjects = relationship("CourseSubject", back_populates="teacher")

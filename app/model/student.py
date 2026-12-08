from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.config.database import Base
from app.model.audit_mixin import AuditMixin


class Student(AuditMixin, Base):
    """Perfil de estudiante: los datos propios del rol (acudiente)."""
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    guardian_name = Column(String, nullable=True)
    guardian_phone = Column(String, nullable=True)

    user = relationship("User", back_populates="student_profile", lazy="selectin")
    enrollments = relationship("Enrollment", back_populates="student")

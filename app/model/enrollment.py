from datetime import date

from sqlalchemy import Column, Date, Enum as SqlEnum, ForeignKey, Integer
from sqlalchemy.orm import relationship

from app.config.database import Base
from app.model.audit_mixin import AuditMixin
from app.model.enrollment_status import EnrollmentStatus


class Enrollment(AuditMixin, Base):
    """Matrícula: en qué curso está cada estudiante."""
    __tablename__ = "enrollments"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    enrollment_date = Column(Date, nullable=False, default=date.today)
    status = Column(SqlEnum(EnrollmentStatus), nullable=False, default=EnrollmentStatus.ACTIVE)

    student = relationship("Student", back_populates="enrollments", lazy="selectin")
    course = relationship("Course", back_populates="enrollments", lazy="selectin")

from sqlalchemy import Column, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship

from app.config.database import Base
from app.model.audit_mixin import AuditMixin


class Course(AuditMixin, Base):
    __tablename__ = "courses"
    __table_args__ = (UniqueConstraint("name", "school_year"),)

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    grade = Column(String, nullable=False)
    school_year = Column(Integer, nullable=False)

    enrollments = relationship("Enrollment", back_populates="course")
    course_subjects = relationship("CourseSubject", back_populates="course")

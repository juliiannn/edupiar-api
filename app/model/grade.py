from sqlalchemy import Column, Enum as SqlEnum, ForeignKey, Integer, Numeric, UniqueConstraint
from sqlalchemy.orm import relationship

from app.config.database import Base
from app.model.audit_mixin import AuditMixin
from app.model.period import Period


class Grade(AuditMixin, Base):
    __tablename__ = "grades"
    __table_args__ = (UniqueConstraint("student_id", "course_subject_id", "period"),)

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    course_subject_id = Column(Integer, ForeignKey("course_subjects.id"), nullable=False)
    period = Column(SqlEnum(Period), nullable=False)
    value = Column(Numeric(3, 1), nullable=False)

    student = relationship("Student", lazy="selectin")
    course_subject = relationship("CourseSubject", lazy="selectin")

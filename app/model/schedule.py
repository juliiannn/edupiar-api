from sqlalchemy import Column, Enum as SqlEnum, ForeignKey, Integer, Time
from sqlalchemy.orm import relationship

from app.config.database import Base
from app.model.audit_mixin import AuditMixin
from app.model.day_of_week import DayOfWeek


class Schedule(AuditMixin, Base):
    __tablename__ = "schedules"

    id = Column(Integer, primary_key=True, index=True)
    course_subject_id = Column(Integer, ForeignKey("course_subjects.id"), nullable=False)
    day_of_week = Column(SqlEnum(DayOfWeek), nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)

    course_subject = relationship("CourseSubject", back_populates="schedules", lazy="selectin")

from sqlalchemy import Column, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import relationship

from app.config.database import Base
from app.model.audit_mixin import AuditMixin


class CourseSubject(AuditMixin, Base):
    """Asignación: qué docente dicta cada materia en cada curso (una "clase")."""
    __tablename__ = "course_subjects"
    __table_args__ = (UniqueConstraint("course_id", "subject_id"),)

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=False)

    course = relationship("Course", back_populates="course_subjects", lazy="selectin")
    subject = relationship("Subject", back_populates="course_subjects", lazy="selectin")
    teacher = relationship("Teacher", back_populates="course_subjects", lazy="selectin")
    schedules = relationship("Schedule", back_populates="course_subject")

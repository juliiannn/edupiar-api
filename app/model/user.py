from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.config.database import Base
from app.model.audit_mixin import AuditMixin
from app.model.user_role import UserRole


class User(AuditMixin, Base):
    """Cuenta de acceso de cualquier persona del colegio. Los datos propios de cada rol van en su perfil
    (students, teachers, coordinators, rectors); el administrador no tiene perfil."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    document = Column(String, unique=True, nullable=False, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    full_name = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    password = Column(String, nullable=False)
    enabled = Column(Boolean, nullable=False, default=True)
    must_change_password = Column(Boolean, nullable=False, default=True)
    # Aumenta cada vez que cambia o se restablece la contraseña: invalida los tokens anteriores
    token_version = Column(Integer, nullable=False, default=0, server_default="0")
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False, index=True)

    student_profile = relationship("Student", back_populates="user", uselist=False)
    teacher_profile = relationship("Teacher", back_populates="user", uselist=False)
    coordinator_profile = relationship("Coordinator", back_populates="user", uselist=False)
    rector_profile = relationship("Rector", back_populates="user", uselist=False)
    role_ref = relationship("Role", back_populates="users", lazy="joined")

    @property
    def role(self) -> UserRole:
        """current_user.role.value. Es de solo lectura; para asignar un rol usa role_id."""
        return UserRole(self.role_ref.nombre)

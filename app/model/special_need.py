from sqlalchemy import Column, Integer, String

from app.config.database import Base
from app.model.audit_mixin import AuditMixin


class SpecialNeed(AuditMixin, Base):
    """Tipo de discapacidad (Decreto 1421 de 2017). Lo administra el administrador."""
    __tablename__ = "special_needs"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, unique=True, nullable=False)
    descripcion = Column(String, nullable=True)

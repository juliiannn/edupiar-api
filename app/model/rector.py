from sqlalchemy import Column, ForeignKey, Integer
from sqlalchemy.orm import relationship

from app.config.database import Base
from app.model.audit_mixin import AuditMixin


class Rector(AuditMixin, Base):
    """Perfil de rector."""
    __tablename__ = "rectors"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)

    user = relationship("User", back_populates="rector_profile", lazy="selectin")

from typing import List, Optional

from sqlalchemy import func, or_

from app.model import Role, User
from app.repository.base_repository import BaseRepository


class UserRepository(BaseRepository):

    def find_by_id(self, user_id: int) -> Optional[User]:
        return self.db.query(User).filter(User.id == user_id).first()

    def find_active_by_id(self, user_id: int) -> Optional[User]:
        return self.db.query(User).filter(User.id == user_id, User.estado.is_(True)).first()

    def find_by_email(self, email: str) -> Optional[User]:
        return self.db.query(User).filter(User.email == email).first()

    def find_active_by_email(self, email: str) -> Optional[User]:
        return self.db.query(User).filter(User.email == email, User.estado.is_(True)).first()

    def find_active_by_id_and_role(self, user_id: int, role: str) -> Optional[User]:
        return (self.db.query(User).join(Role).filter(User.id == user_id, User.estado.is_(True),
                                                      User.enabled.is_(True), Role.nombre == role).first())

    def search(self, role: Optional[str], text: Optional[str], include_inactive: bool) -> List[User]:
        query = self.db.query(User).join(Role)
        if role:
            query = query.filter(Role.nombre == role)
        if not include_inactive:
            query = query.filter(User.estado.is_(True))
        if text:
            pattern = f"%{text.lower()}%"
            query = query.filter(or_(func.lower(User.full_name).like(pattern), User.document.like(pattern),
                                     func.lower(User.email).like(pattern)))
        return query.order_by(User.full_name).all()

    def exists_by_document(self, document: str) -> bool:
        return self.db.query(User).filter(User.document == document).first() is not None

    def exists_by_email(self, email: str) -> bool:
        return self.db.query(User).filter(User.email == email).first() is not None

    def exists_by_email_and_id_not(self, email: str, user_id: int) -> bool:
        return self.db.query(User).filter(User.email == email, User.id != user_id).first() is not None

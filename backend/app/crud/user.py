from __future__ import annotations

from typing import Optional

from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.crud.base import CRUDBase
from app.models.user import User


class CRUDUser(CRUDBase[User]):
    def get_by_email(self, db: Session, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email.lower()).first()

    def create_user(
        self,
        db: Session,
        *,
        email: str,
        password: str,
        full_name: str = "",
        role: str = "user",
    ) -> User:
        obj = User(
            email=email.lower(),
            full_name=full_name,
            hashed_password=hash_password(password),
            role=role,
        )
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    def authenticate(self, db: Session, email: str, password: str) -> Optional[User]:
        user = self.get_by_email(db, email)
        if not user or not verify_password(password, user.hashed_password):
            return None
        return user

    def update_user(self, db: Session, db_obj: User, data: dict) -> User:
        if data.get("password"):
            db_obj.hashed_password = hash_password(data.pop("password"))
        return self.update(db, db_obj, data)


user = CRUDUser(User)

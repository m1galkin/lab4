from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import UserCreate
from app.core.security import get_password_hash
from uuid import UUID
from typing import Optional
import hashlib


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_email(self, email: str) -> Optional[User]:
        return self.db.query(User).filter(User.email == email).first()

    def get_by_id(self, user_id: UUID) -> Optional[User]:
        return self.db.query(User).filter(User.id == user_id).first()

    def create(self, user_data: UserCreate) -> User:
        hashed_password = get_password_hash(user_data.password)
        
        user = User(
            email=user_data.email,
            hashed_password=hashed_password,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def get_or_create_oauth_user(self, email: str, provider: str, provider_id: str, 
                                first_name: str = None, last_name: str = None, avatar: str = None) -> User:
        user = self.get_by_email(email)
        if user:
            if provider == "yandex":
                user.yandex_id = provider_id
            user.first_name = first_name or user.first_name
            user.last_name = last_name or user.last_name
            user.avatar_url = avatar or user.avatar_url
            self.db.commit()
            self.db.refresh(user)
            return user

        user = User(
            email=email,
            first_name=first_name,
            last_name=last_name,
            avatar_url=avatar,
        )
        if provider == "yandex":
            user.yandex_id = provider_id
        
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
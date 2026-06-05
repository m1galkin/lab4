import hashlib
from sqlalchemy.orm import Session
from app.models.token import RefreshToken
from datetime import datetime, timedelta
from uuid import UUID
from typing import Optional


class TokenRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_refresh_token(self, user_id: UUID, token: str, expires_delta: timedelta) -> RefreshToken:
        token_hash = hashlib.sha256(token.encode()).hexdigest()  # Нужно импортировать hashlib

        refresh_token = RefreshToken(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=datetime.utcnow() + expires_delta,
        )
        self.db.add(refresh_token)
        self.db.commit()
        self.db.refresh(refresh_token)
        return refresh_token
    
    def get_token_by_hash(self, token_hash: str) -> Optional[RefreshToken]:
        """Ищет токен в БД по его хешу"""
        return self.db.query(RefreshToken).filter(RefreshToken.token_hash == token_hash).first()

    def revoke_token(self, token_hash: str):
        """Отзывает конкретный токен (для эндпоинта /logout)"""
        token = self.get_token_by_hash(token_hash)
        if token:
            token.revoked = True
            self.db.commit()

    def revoke_all_for_user(self, user_id: UUID):
        """Отзывает все токены пользователя (для эндпоинта /logout-all)"""
        self.db.query(RefreshToken).filter(
    RefreshToken.user_id == user_id,
    RefreshToken.revoked == False
).update({"revoked": True})
        self.db.commit()
import requests
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import timedelta
from uuid import UUID

from app.core.config import settings
from app.repository.user_repo import UserRepository
from app.repository.token_repo import TokenRepository
from app.core.security import (
    verify_password, 
    create_access_token, 
    create_refresh_token, 
    hash_token,
    decode_refresh_token
)
from app.schemas.user import UserCreate
from app.schemas.auth import Token

class AuthService:
    def __init__(self, db: Session):
        self.user_repo = UserRepository(db)
        self.token_repo = TokenRepository(db)

    def register(self, user_data: UserCreate) -> Token:
        if self.user_repo.get_by_email(user_data.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Пользователь с таким email уже существует"
            )

        user = self.user_repo.create(user_data)
        access_token = create_access_token({"sub": str(user.id)})
        refresh_token = create_refresh_token({"sub": str(user.id)})

        self.token_repo.create_refresh_token(
            user_id=user.id, 
            token=refresh_token, 
            expires_delta=timedelta(days=7)
        )

        return Token(access_token=access_token, refresh_token=refresh_token)

    def login(self, email: str, password: str) -> Token:
        user = self.user_repo.get_by_email(email)
        if not user or not user.hashed_password or not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Неверный email или пароль"
            )

        access_token = create_access_token({"sub": str(user.id)})
        refresh_token = create_refresh_token({"sub": str(user.id)})

        self.token_repo.create_refresh_token(
            user_id=user.id, 
            token=refresh_token, 
            expires_delta=timedelta(days=7)
        )

        return Token(access_token=access_token, refresh_token=refresh_token)

    def refresh(self, refresh_token: str) -> Token:
        payload = decode_refresh_token(refresh_token)
        if not payload or not payload.get("sub"):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Невалидный токен")
        
        user_id = UUID(payload.get("sub"))
        token_hash = hash_token(refresh_token)
        db_token = self.token_repo.get_token_by_hash(token_hash)
        
        if not db_token or db_token.revoked:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Токен отозван или не найден")
            
        self.token_repo.revoke_token(token_hash)
        
        new_access_token = create_access_token({"sub": str(user_id)})
        new_refresh_token = create_refresh_token({"sub": str(user_id)})
        
        self.token_repo.create_refresh_token(
            user_id=user_id, 
            token=new_refresh_token, 
            expires_delta=timedelta(days=7)
        )
        
        return Token(access_token=new_access_token, refresh_token=new_refresh_token)

    def logout(self, refresh_token: str):
        token_hash = hash_token(refresh_token)
        self.token_repo.revoke_token(token_hash)

    def logout_all(self, user_id: UUID):
        self.token_repo.revoke_all_for_user(user_id)

    def yandex_callback(self, code: str) -> Token:
        """Обработка ответа от Яндекса и генерация локальной сессии"""
        
        token_url = "https://oauth.yandex.ru/token"
        payload = {
            "grant_type": "authorization_code",
            "code": code,
            "client_id": settings.YANDEX_CLIENT_ID,
            "client_secret": settings.YANDEX_CLIENT_SECRET,
            "redirect_uri": settings.YANDEX_REDIRECT_URI
        }
        
        token_res = requests.post(token_url, data=payload)
        if token_res.status_code != 200:
            raise HTTPException(status_code=400, detail="Ошибка получения токена от Яндекса")
            
        yandex_access_token = token_res.json().get("access_token")
        
        user_info_url = "https://login.yandex.ru/info?format=json"
        user_res = requests.get(user_info_url, headers={"Authorization": f"OAuth {yandex_access_token}"})
        
        if user_res.status_code != 200:
            raise HTTPException(status_code=400, detail="Ошибка получения профиля от Яндекса")
            
        user_data = user_res.json()
        
        email = user_data.get("default_email")
        if not email and user_data.get("emails"):
            email = user_data.get("emails")[0]
            
        if not email:
            raise HTTPException(status_code=400, detail="Яндекс не предоставил email")

        user = self.user_repo.get_or_create_oauth_user(
            email=email,
            provider="yandex",
            provider_id=user_data.get("id"),
            first_name=user_data.get("first_name"),
            last_name=user_data.get("last_name")
        )
        
        local_access = create_access_token({"sub": str(user.id)})
        local_refresh = create_refresh_token({"sub": str(user.id)})
        
        self.token_repo.create_refresh_token(
            user_id=user.id, 
            token=local_refresh, 
            expires_delta=timedelta(days=7)
        )
        
        return Token(access_token=local_access, refresh_token=local_refresh)
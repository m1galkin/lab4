from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str
    DB_HOST: str = "postgres"
    DB_PORT: int = 5432

    ENVIRONMENT: str = "development"

    # Application
    APP_PORT: int = 4200

    # JWT
    JWT_ACCESS_SECRET: str = "super_secret_access_key_change_in_prod"
    JWT_REFRESH_SECRET: str = "super_secret_refresh_key_change_in_prod"
    JWT_ACCESS_EXPIRATION: str = "15m"
    JWT_REFRESH_EXPIRATION: str = "7d"

    # OAuth (Yandex)
    YANDEX_CLIENT_ID: Optional[str] = None
    YANDEX_CLIENT_SECRET: Optional[str] = None
    YANDEX_REDIRECT_URI: str = "http://localhost:4200/auth/oauth/yandex/callback"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
from fastapi.responses import RedirectResponse
from fastapi import APIRouter, Depends, Response, Request, status, HTTPException
from sqlalchemy.orm import Session
import secrets
from fastapi.security import OAuth2PasswordRequestForm

from app.core.config import settings
from app.core.database import get_db
from app.services.auth_service import AuthService
from app.schemas.auth import MessageResponse
from app.schemas.user import UserLogin, UserCreate, UserProfile
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Auth"])

def set_auth_cookies(response: Response, access_token: str, refresh_token: str):
    response.set_cookie(
        key="access_token", value=access_token, httponly=True, samesite="lax", max_age=15 * 60
    )
    response.set_cookie(
        key="refresh_token", value=refresh_token, httponly=True, samesite="lax", max_age=7 * 24 * 60 * 60
    )

def clear_auth_cookies(response: Response):
    response.delete_cookie("access_token", httponly=True, samesite="lax")
    response.delete_cookie("refresh_token", httponly=True, samesite="lax")

@router.post(
    "/register", 
    response_model=MessageResponse, 
    status_code=status.HTTP_201_CREATED,
    summary="Регистрация нового пользователя",
    responses={
        201: {"description": "Пользователь успешно зарегистрирован (куки установлены)"},
        400: {"description": "Ошибка: Email уже занят или имеет неверный формат"},
        422: {"description": "Ошибка валидации входных данных"}
    }
)
def register(user_data: UserCreate, response: Response, db: Session = Depends(get_db)):
    service = AuthService(db)
    tokens = service.register(user_data)
    set_auth_cookies(response, tokens.access_token, tokens.refresh_token)
    return {"message": "Пользователь успешно зарегистрирован"}

@router.post(
    "/login",
    summary="Авторизация пользователя (Логин)",
    description="Принимает email (в поле username) и пароль. Возвращает токены и устанавливает их в HttpOnly куки.",
    responses={
        200: {"description": "Успешный вход"},
        401: {"description": "Неверный логин или пароль"},
        422: {"description": "Ошибка валидации данных формы"}
    }
)
def login(response: Response, credentials: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    service = AuthService(db)
    
    # В Swagger-форме поле всегда называется 'username', 
    # но мы вводим туда наш email
    tokens = service.login(credentials.username, credentials.password)
    
    # Устанавливаем куки в браузер!
    set_auth_cookies(response, tokens.access_token, tokens.refresh_token)
    
    # Также отдаем JSON для встроенной кнопки Authorize в Swagger
    return {
        "access_token": tokens.access_token,
        "refresh_token": tokens.refresh_token,
        "token_type": "bearer"
    }

@router.post(
    "/refresh", 
    response_model=MessageResponse,
    summary="Обновление Access-токена",
    description="Достает текущий refresh_token из куки и выдает новую пару токенов.",
    responses={
        200: {"description": "Токены успешно обновлены"},
        401: {"description": "Refresh token отсутствует, просрочен или отозван (revoked)"}
    }
)
def refresh(request: Request, response: Response, db: Session = Depends(get_db)):
    refresh_token = request.cookies.get("refresh_token")
    if not refresh_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token отсутствует")
    
    service = AuthService(db)
    tokens = service.refresh(refresh_token)
    set_auth_cookies(response, tokens.access_token, tokens.refresh_token)
    return {"message": "Токены успешно обновлены"}

@router.post(
    "/logout", 
    response_model=MessageResponse,
    summary="Выход из системы (Logout)",
    description="Удаляет куки из браузера и отзывает (soft delete) текущий refresh_token в БД.",
    responses={
        200: {"description": "Успешный выход"}
    }
)
def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    refresh_token = request.cookies.get("refresh_token")
    if refresh_token:
        service = AuthService(db)
        service.logout(refresh_token)
    
    clear_auth_cookies(response)
    return {"message": "Успешный выход"}

@router.post(
    "/logout-all", 
    response_model=MessageResponse,
    summary="Выход со всех устройств",
    description="Требует авторизации. Отзывает абсолютно все активные refresh_token текущего пользователя.",
    responses={
        200: {"description": "Успешный выход со всех устройств"},
        401: {"description": "Не авторизован (отсутствует токен)"}
    }
)
def logout_all(
    response: Response, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    service = AuthService(db)
    service.logout_all(current_user.id)
    clear_auth_cookies(response)
    return {"message": "Успешный выход со всех устройств"}

@router.get(
    "/whoami", 
    response_model=UserProfile,
    summary="Получить профиль текущего пользователя",
    description="Возвращает информацию о пользователе на основе куки access_token.",
    responses={
        200: {"description": "Профиль успешно получен"},
        401: {"description": "Не авторизован (токен недействителен или отсутствует)"}
    }
)
def whoami(current_user: User = Depends(get_current_user)):
    return current_user

@router.get(
    "/oauth/yandex",
    summary="Инициация OAuth 2.0 авторизации через Яндекс",
    description=(
        "**Шаг 1 потока Authorization Code Grant.**\n\n"
        "Генерирует параметр `state` для защиты от CSRF-атак, сохраняет его во временную куку "
        "и перенаправляет пользователя на сервер Яндекса для подтверждения входа."
    ),
    responses={
        307: {"description": "Редирект на форму авторизации Яндекса"}
    }
)
def yandex_oauth_login():
    """Инициация входа через Яндекс (Генерация ссылки и state)"""
    state = secrets.token_urlsafe(16)
    
    url = (
        f"https://oauth.yandex.ru/authorize"
        f"?response_type=code"
        f"&client_id={settings.YANDEX_CLIENT_ID}"
        f"&redirect_uri={settings.YANDEX_REDIRECT_URI}"
        f"&state={state}"
    )
    
    response = RedirectResponse(url)
    response.set_cookie(key="oauth_state", value=state, httponly=True, max_age=600)
    return response


@router.get(
    "/oauth/yandex/callback",
    summary="Callback URL для Яндекса (Обработка ответа)",
    description=(
        "**Шаг 2 потока Authorization Code Grant.**\n\n"
        "Принимает `code` и `state` от Яндекса. Сверяет `state` с кукой (защита от CSRF). "
        "Затем делает скрытый запрос к Яндексу, обменивает `code` на токены Яндекса, получает профиль пользователя, "
        "регистрирует его в локальной БД (если новый) и выдает наши JWT-токены в HttpOnly куках."
    ),
    responses={
        307: {"description": "Успешная авторизация, редирект на главную страницу (с установкой кук)"},
        400: {"description": "Ошибка CSRF (не совпадает state) или неверный code"}
    }
)
def yandex_oauth_callback(
    request: Request,
    code: str,
    state: str,
    db: Session = Depends(get_db)
):
    """Обработка ответа от Яндекса"""
    
    saved_state = request.cookies.get("oauth_state")
    if not saved_state or saved_state != state:
        raise HTTPException(status_code=400, detail="Invalid state parameter (CSRF protection)")
    
    service = AuthService(db)
    tokens = service.yandex_callback(code)
    
    response = RedirectResponse("http://localhost:4200/") 
    
    set_auth_cookies(response, tokens.access_token, tokens.refresh_token)
    response.delete_cookie("oauth_state")
    
    return response
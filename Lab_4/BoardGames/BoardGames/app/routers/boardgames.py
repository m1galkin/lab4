from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from uuid import UUID

from app.core.database import get_db
from app.core.exceptions import NotFoundException
from app.services.boardgame_service import BoardGameService
from app.schemas.boardgame import BoardGameCreate, BoardGameUpdate, BoardGameResponse
from app.schemas.pagination import PaginationParams, PaginatedResponse
from app.core.dependencies import get_current_user
from app.models.user import User

# Подключаем роутер и сразу вешаем тег на все эндпоинты внутри него
router = APIRouter(prefix="/boardgames", tags=["Board Games"])
service = BoardGameService()

@router.get(
    "/", 
    response_model=PaginatedResponse[BoardGameResponse],
    summary="Получить список всех настольных игр",
    responses={
        200: {"description": "Успешное получение списка игр"}
    }
)
def get_all(params: PaginationParams = Depends(), db: Session = Depends(get_db)):
    items, total = service.get_all(db, params)
    return PaginatedResponse.create(
        data=items, 
        total=total, 
        page=params.page, 
        limit=params.limit
    )

@router.get(
    "/{game_id}", 
    response_model=BoardGameResponse,
    summary="Получить информацию об игре по ID",
    responses={
        200: {"description": "Игра успешно найдена"},
        404: {"description": "Игра с таким ID не найдена"}
    }
)
def get_by_id(game_id: UUID, db: Session = Depends(get_db)):
    try:
        return service.get_by_id(db, game_id)
    except ValueError:
        raise NotFoundException("Игра не найдена")

@router.post(
    "/", 
    response_model=BoardGameResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать новую настольную игру",
    responses={
        201: {"description": "Игра успешно создана"},
        401: {"description": "Не авторизован (отсутствует кука)"},
        422: {"description": "Ошибка валидации входных данных"}
    }
)
def create(
    game_data: BoardGameCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user) # Защита!
):
    return service.create(db, game_data, current_user.id)

@router.put(
    "/{game_id}", 
    response_model=BoardGameResponse,
    summary="Обновить данные игры (только для владельца)",
    responses={
        200: {"description": "Игра успешно обновлена"},
        401: {"description": "Не авторизован"},
        403: {"description": "Недостаточно прав (попытка изменить чужую игру)"},
        404: {"description": "Игра не найдена"},
        422: {"description": "Ошибка валидации"}
    }
)
def update(
    game_id: UUID, 
    game_data: BoardGameUpdate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user) # Защита!
):
    try:
        return service.update(db, game_id, game_data, current_user.id)
    except ValueError:
        raise NotFoundException("Игра не найдена")

@router.patch(
    "/{game_id}", 
    response_model=BoardGameResponse,
    summary="Частично обновить данные игры (только для владельца)",
    responses={
        200: {"description": "Игра успешно обновлена"},
        401: {"description": "Не авторизован"},
        403: {"description": "Недостаточно прав"},
        404: {"description": "Игра не найдена"},
        422: {"description": "Ошибка валидации"}
    }
)
def partial_update(
    game_id: UUID, 
    game_data: BoardGameUpdate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user) 
):
    try:
        return service.update(db, game_id, game_data, current_user.id)
    except ValueError:
        raise NotFoundException("Игра не найдена")

@router.delete(
    "/{boardgame_id}",
    summary="Удалить игру (только для владельца)",
    responses={
        200: {"description": "Игра успешно удалена"},
        401: {"description": "Не авторизован"},
        403: {"description": "Недостаточно прав (попытка удалить чужую игру)"},
        404: {"description": "Игра не найдена"}
    }
)
def delete_boardgame(
    boardgame_id: UUID, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user) 
):
    service.soft_delete(db, boardgame_id, current_user.id) 
    return {"message": "Игра успешно удалена"}
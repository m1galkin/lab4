from sqlalchemy.orm import Session
from uuid import UUID
from fastapi import HTTPException, status

from app.models.boardgame import BoardGame
from app.repository.boardgame_repo import BoardGameRepository
from app.schemas.boardgame import BoardGameCreate, BoardGameUpdate
from app.schemas.pagination import PaginationParams

class BoardGameService:
    def __init__(self):
        self.repo = BoardGameRepository()

    def get_all(self, db: Session, params: PaginationParams):
        items, total = self.repo.get_all(db, params)
        return items, total

    def get_by_id(self, db: Session, game_id: UUID):
        game = self.repo.get_by_id(db, game_id)
        if not game:
            raise ValueError("Игра не найдена")
        return game

    def create(self, db: Session, game_data: BoardGameCreate, current_user_id: UUID):
        game_dict = game_data.model_dump()
        game_dict["owner_id"] = current_user_id
        game = BoardGame(**game_dict)
        return self.repo.create(db, game)

    def update(self, db: Session, game_id: UUID, game_data: BoardGameUpdate, current_user_id: UUID):
        game = self.repo.get_by_id(db, game_id)
        if not game:
            raise ValueError("Игра не найдена")
            
        if game.owner_id != current_user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="У вас нет прав на изменение этой записи"
            )

        update_data = game_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(game, key, value)
        
        return self.repo.update(db, game)

    def soft_delete(self, db: Session, game_id: UUID, current_user_id: UUID):
        game = self.repo.get_by_id(db, game_id)
        if not game:
            raise ValueError("Игра не найдена")
            
        if game.owner_id != current_user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="У вас нет прав на удаление этой записи"
            )

        return self.repo.soft_delete(db, game)
from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID
from typing import Optional

class BoardGameBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="Название настольной игры", examples=["Название игры"])
    description: Optional[str] = Field(None, max_length=1000, description="Краткие правила и описание", examples=["Описание игры"])
    publisher: Optional[str] = Field(None, max_length=150, description="Издатель (компания)", examples=["Отец"])
    year: Optional[int] = Field(None, ge=1900, le=2030, description="Год издания", examples=[2000])
    min_players: Optional[int] = Field(None, ge=1, description="Минимальное количество игроков", examples=[2])
    max_players: Optional[int] = Field(None, description="Максимальное количество игроков", examples=[3])
    play_time_minutes: Optional[int] = Field(None, ge=1, description="Примерное время партии в минутах", examples=[15])
    difficulty: Optional[str] = Field(None, pattern="^(easy|medium|hard)$", description="Уровень сложности", examples=["Средний"])

class BoardGameCreate(BoardGameBase):
    pass

class BoardGameUpdate(BoardGameBase):
    pass

class BoardGameResponse(BoardGameBase):
    id: UUID = Field(..., description="Уникальный идентификатор игры", examples=["123e4567-e89b-12d3-a456-426614174000"])
    owner_id: UUID = Field(..., description="Идентификатор пользователя-создателя (владельца)", examples=["987e6543-e21b-12d3-a456-426614174000"])
    created_at: datetime = Field(..., description="Дата и время добавления в базу", examples=["2024-05-29T12:00:00Z"])
    updated_at: datetime = Field(..., description="Дата и время последнего изменения", examples=["2024-05-29T12:30:00Z"])

    class Config:
        from_attributes = True
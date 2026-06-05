from pydantic import BaseModel
from typing import Generic, TypeVar, List, Optional

T = TypeVar("T")

class PaginationParams(BaseModel):
    page: int = 1
    limit: int = 10

    def __init__(self, page: int = 1, limit: int = 10):
        super().__init__(page=page, limit=limit)
        self.page = max(1, self.page)
        self.limit = max(1, min(100, self.limit))  

class PaginatedResponse(BaseModel, Generic[T]):
    data: List[T]
    meta: dict

    @classmethod
    def create(cls, data: List[T], total: int, page: int, limit: int):
        total_pages = (total + limit - 1) // limit
        return cls(
            data=data,
            meta={
                "total": total,
                "page": page,
                "limit": limit,
                "total_pages": total_pages
            }
        )

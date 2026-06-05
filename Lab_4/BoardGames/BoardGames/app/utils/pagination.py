from sqlalchemy import func, select
from sqlalchemy.orm import Session
from sqlalchemy.sql import Select
from app.schemas.pagination import PaginationParams

def paginate(db: Session, query: Select, params: PaginationParams):
    offset = (params.page - 1) * params.limit
    
    total = db.scalar(select(func.count()).select_from(query.subquery()))
    
    items = db.scalars(query.offset(offset).limit(params.limit)).all()
    
    return items, total
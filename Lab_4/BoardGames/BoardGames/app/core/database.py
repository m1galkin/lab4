from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATABASE_URL = f"postgresql+psycopg2://{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"

engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Импорт моделей
from app.models.boardgame import BoardGame
from app.models.user import User
from app.models.token import RefreshToken

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """Создает все таблицы при запуске"""
    logger.info("=== Начинаем создание таблиц в БД ===")
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Все таблицы успешно созданы!")
        
        # Показываем список таблиц
        from sqlalchemy import inspect
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        logger.info(f"Таблицы в базе данных: {tables}")
    except Exception as e:
        logger.error(f"❌ Ошибка создания таблиц: {e}")
        raise
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import create_db_tables
from app.routes import categories, posts


logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    logger.info("       -> Приложение запускается. Создаем базу данных...")
    await create_db_tables()
    logger.info("       -> База данных инициализирована.")
    yield
    logger.info("       -> Приложение завершает работу.")


app = FastAPI(title="Просто Блог на FastAPI и SQLAlchemy 2.0", lifespan=lifespan)


app.include_router(categories.router)
app.include_router(posts.router)


@app.get("/")
async def root() -> dict[str, str]:
    """Корневой эндпойнт"""
    return {"message": "Это проект из курса 'Продвинутый FastAPI для продолжающих'"}

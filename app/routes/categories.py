from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app import schemas
from app.database import get_async_db
from app.models.category import Category


router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("/")
async def read_categories(
    skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_async_db)
) -> schemas.CategoriesList:
    """Получить список всех категорий"""
    result = await db.scalars(select(Category).offset(skip).limit(limit))
    categories = result.all()
    return schemas.CategoriesList(categories=[schemas.Category.model_validate(category) for category in categories])


@router.post("/", status_code=201)
async def create_category(category: schemas.Category, db: AsyncSession = Depends(get_async_db)) -> schemas.Category:
    """Создать новую категорию"""
    db_category = await db.scalar(select(Category).where(Category.name == category.name))
    if db_category:
        raise HTTPException(status_code=400, detail="Category with this name already exists")
    db_category = Category(name=category.name)
    db.add(db_category)
    await db.commit()
    await db.refresh(db_category)
    return schemas.Category.model_validate(db_category)


@router.get("/{category_id}")
async def read_category(category_id: int, db: AsyncSession = Depends(get_async_db)) -> schemas.Category:
    """Получить категорию по ID"""
    db_category = await db.scalar(select(Category).where(Category.id == category_id))
    if db_category is None:
        raise HTTPException(status_code=404, detail="Category not found")
    return schemas.Category.model_validate(db_category)

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app import schemas
from app.database import get_async_db
from app.models.category import Category
from app.models.post import Post


router = APIRouter(prefix="/posts", tags=["posts"])


@router.get("/")
async def read_posts(
    category_id: int | None = None, skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_async_db)
) -> schemas.PostsList:
    """Получить список всех постов или постов по ID категории."""
    query = select(Post)
    if category_id is not None:
        category = await db.scalar(select(Category).where(Category.id == category_id))
        if category is None:
            raise HTTPException(status_code=404, detail="Category not found")
        query = query.filter(Post.catagory_id == category_id)
    results = await db.scalars(query.offset(skip).limit(limit))
    posts = results.all()
    return schemas.PostsList(posts=[schemas.Post.model_validate(post) for post in posts])


@router.post("/", status_code=201)
async def create_post(post: schemas.Post, db: AsyncSession = Depends(get_async_db)) -> schemas.Post:
    """Создать новый пост."""
    category = await db.scalar(select(Category).where(Category.id == post.category_id))
    if category is None:
        raise HTTPException(status_code=400, detail="Invalid category_id")
    db_post = Post(title=post.title, content=post.content, category_id=post.category_id)

    db.add(db_post)
    await db.commit()
    await db.refresh(db_post)
    return schemas.Post.model_validate(db_post)


@router.get("/{post_id}")
async def read_post(post_id: int, db: AsyncSession = Depends(get_async_db)) -> schemas.Post:
    """Получить пост по ID"""
    db_post = await db.scalar(select(Post).where(Post.id == post_id))
    if db_post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    return schemas.Post.model_validate(db_post)

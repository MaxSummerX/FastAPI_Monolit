from pydantic import BaseModel, ConfigDict


class CategoryBase(BaseModel):
    name: str


class Category(CategoryBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class CategoriesList(BaseModel):
    categories: list[Category]


class PostBase(BaseModel):
    title: str
    content: str
    category_id: int


class Post(PostBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class PostsList(BaseModel):
    posts: list[Post]

from typing import Optional, List, Union
from pydantic import BaseModel, Field


class Catesgory(BaseModel):
    name: str
    parent_category: Optional["Catesgory"] = Field(default=None)
    child_categories: Union[List["Catesgory"], "Catesgory", None] = Field(default=None)

    class Config:
        orm_mode  = True

class Tag(BaseModel):
    name: str
    articles: Union[List["Article"], "Article", None] = Field(default=None)

class Article(BaseModel):
    title: str
    author: "User"


class User(BaseModel):
    username: str
    articles: "Article"


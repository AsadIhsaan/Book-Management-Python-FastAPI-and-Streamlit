from pydantic import BaseModel, Field
from typing import Optional

class BookBase(BaseModel):
    title: str = Field(..., min_length=1, example="The Great Gatsby")
    author: str = Field(..., min_length=1, example="F. Scott Fitzgerald")
    published_year: Optional[int] = Field(None, example=1925)

class BookCreate(BookBase):
    pass

class Book(BookBase):
    id: int

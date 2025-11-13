from fastapi import APIRouter
from typing import List
from ..models import Book, BookCreate, BookBase
from .. import crud

router = APIRouter(prefix="/books", tags=["Books"])

@router.post("/", response_model=Book, status_code=201)
def create_book(book: BookCreate):
    return crud.create_book(book)

@router.get("/", response_model=List[Book])
def read_books():
    return crud.get_all_books()

@router.get("/{book_id}", response_model=Book)
def read_book(book_id: int):
    return crud.get_book_by_id(book_id)

@router.put("/{book_id}", response_model=Book)
def update_book(book_id: int, book: BookBase):
    return crud.update_book(book_id, book)

@router.delete("/{book_id}")
def delete_book(book_id: int):
    return crud.delete_book(book_id)

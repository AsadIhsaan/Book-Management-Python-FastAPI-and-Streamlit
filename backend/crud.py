import sqlite3
from fastapi import HTTPException
from .database import get_db_connection
from .models import Book, BookBase, BookCreate

def create_book(book: BookCreate) -> Book:
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO books (title, author, published_year) VALUES (?, ?, ?)",
            (book.title, book.author, book.published_year)
        )
        conn.commit()
        book_id = cursor.lastrowid
        return Book(id=book_id, **book.dict())

def get_all_books():
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM books")
        books = cursor.fetchall()
        return [Book(**dict(book)) for book in books]

def get_book_by_id(book_id: int) -> Book:
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM books WHERE id = ?", (book_id,))
        book = cursor.fetchone()
        if not book:
            raise HTTPException(status_code=404, detail="Book not found")
        return Book(**dict(book))

def update_book(book_id: int, book: BookBase) -> Book:
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM books WHERE id = ?", (book_id,))
        existing = cursor.fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Book not found")

        cursor.execute(
            "UPDATE books SET title = ?, author = ?, published_year = ? WHERE id = ?",
            (book.title, book.author, book.published_year, book_id)
        )
        conn.commit()
        return Book(id=book_id, **book.dict())

def delete_book(book_id: int):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM books WHERE id = ?", (book_id,))
        existing = cursor.fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Book not found")

        cursor.execute("DELETE FROM books WHERE id = ?", (book_id,))
        conn.commit()
        return {"message": f"Book with id {book_id} deleted successfully."}

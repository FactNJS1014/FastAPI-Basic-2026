from fastapi import HTTPException, APIRouter
from sqlalchemy import select, update, delete
from models import tb_book
from database import get_connection

router = APIRouter(prefix="/books", tags=["Books"])

@router.get("/")
async def list_books():
    with get_connection() as conn:
        result = conn.execute(select(tb_book).order_by(tb_book.c.id)).all()
        return [dict(row._mapping) for row in result]

@router.get("/{id}")
async def get_book(id: int):
    with get_connection() as conn:
        result = conn.execute(select(tb_book).where(tb_book.c.id == id)).first()
        if not result:
            raise HTTPException(status_code=404, detail="Book not found")
        return dict(row._mapping)

@router.post("/")
async def create_book(book: dict):
    with get_connection() as conn:
        conn.execute(insert(tb_book).values(
            name=book["name"],
            price=book["price"],
        )) 
    return {"message": "Book created"}

@router.put("/{id}")
async def update_book(id: int, book: dict):
    with get_connection() as conn:
        conn.execute(update(tb_book).where(tb_book.c.id == id).values(
            name=book["name"],
            price=book["price"],
        )) 
    return {"message": "Book updated"}

@router.delete("/{id}")
async def delete_book(id: int):
    with get_connection() as conn:
        conn.execute(delete(tb_book).where(tb_book.c.id == id)) 
    return {"message": "Book deleted"}


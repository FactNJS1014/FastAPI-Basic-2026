from fastapi import FastAPI, HTTPException
from contextlib import contextmanager
from sqlalchemy import (
    create_engine,
    MetaData,
    Table,
    Column,
    Integer,
    String,    
    Float,
    insert,
    select,
    update,
    delete,
)

from dotenv import load_dotenv
import os
load_dotenv()

from pydantic import BaseModel
from typing import Optional

class Book(BaseModel):    
    name: str
    price: float
    remark: Optional[str] = None

#-------------------Database-------------------

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL,echo=False,future=True)
metadata = MetaData()

#-------------------Tables-------------------
tb_book = Table(
    "book",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("name", String, nullable=False),
    Column("price", Float, nullable=False),
    Column("remark", String, nullable=True),
)

metadata.create_all(engine)

@contextmanager
def get_connection():
    conn = engine.connect()
    trans = conn.begin()
    try:
        yield conn
        trans.commit()
    except:
        trans.rollback()
    finally:
        conn.close()

app = FastAPI()

@app.get("/books")
async def list_books():
    with get_connection() as conn:
        result = conn.execute(select(tb_book).order_by(tb_book.c.id)).all()
        return [dict(row._mapping) for row in result]


@app.get("/books/{id}")
async def get_book(id: int):
    with get_connection() as conn:
        result = conn.execute(select(tb_book).where(tb_book.c.id == id)).first()
        if not result:
            raise HTTPException(status_code=404, detail="Book not found")
        return dict(row._mapping) 

@app.post("/books")
async def create_book(book: Book):
    with get_connection() as conn:
        conn.execute(insert(tb_book).values(
            books.model_dump()
        )) 
    return {"message": "Book created"}


@app.put("/books/{id}")
async def update_book(id: int, book: dict):
    with get_connection() as conn:
        conn.execute(update(tb_book).where(tb_book.c.id == id).values(
            name=book["name"],
            price=book["price"],
        )) 
    return {"message": "Book updated"}


@app.delete("/books/{id}")
async def delete_book(id: int):
    with get_connection() as conn:
        conn.execute(delete(tb_book).where(tb_book.c.id == id)) 
    return {"message": "Book deleted"}

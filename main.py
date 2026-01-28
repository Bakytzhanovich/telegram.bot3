# from fastapi import FastAPI, HTTPException
# import uvicorn
# from pydantic import BaseModel

# app = FastAPI()

# books = [
#     {
#         "id": 1,
#         "title": "Асихронность в Питоне",
#         "author": "Nurs",
#     },
#     {
#         "id":2,
#         "title": "Backend developer in Python",
#         "author": "Beka"
#     }
# ]


# @app.get("/books", tags=["Books"], summary="Get the book")
# def read_books():
#     return books

# @app.get("/books/{book_id}", tags=["Books"], summary="Get the specefic book")
# def get_book(book_id: int):
#     for book in books:
#         if book["id"] == book_id:
#             return book
#     raise HTTPException(status_code=404, detail = "The book not found")

# class NewBook:
#     title: str
#     author: str



# @app.post("/books")
# def create_book(new_book: NewBook):
#     books.append(
#         {
#             "id": len(books) +  1,
#             "title": new_book.title,
#             "author": new_book.author,
#         }
#     )
#     return{"success": true, "message": "The book added succeffully"}


# if __name__ == "__main__":
#     uvicorn.run( "main.app",reload = True)


# from  pydantic import BaseModel, Field



# data = {
#     "email": "asb@mail",
#     "name": None,
#     "age": 13,
# }


# class UserScheme(BaseModel):
#     email: str
#     name: str | None = Field(max_length=10)
#     age : int = Field(ge=0, le=130)


# UserScheme(**data)
# print(repr(user))

# def func(data_: dict ):
#     data_["age"] += 1 
# from fastapi import FastAPI


# from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
# from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# app = FastAPI()

# engine = create_async_engine('sqlite+aiosqlite:///books.db')

# new_session = async_sessionmaker(engine, expire_on_commit=False)

# async def get_session():
#     async with new_session() as session:
#         yield session


# class Base(DeclarativeBase):
#     pass


# class BookModel(Base):
#     __tablename__ = "books"

#     id: Mapped[int] = mapped_column(primary_key=True)
#     title: Mapped[str]
#     author: Mapped[str]

# @app.post("/setup_datanase")
# async def setup_database():
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.drop_all)
#         await conn.run_sync(Base.metadata.create_all)





# from fastapi import FastAPI, HTTPException, Response, Depends

# from authx import AuthX, AuthXConfig
# from pydantic import BaseModel


# app = FastAPI()

# config = AuthXConfig()
# config.JWT_SECRET_KEY = "SECRET_KEY"
# config.JWT_ACCESS_COOKIE_NAME = "my_access_token"
# config.JWT_TOKEN_LOCATION = ["cookies"]

# security = AuthX(config=config)

# class UserLoginScheme(BaseModel):
#     username : str
#     password: str



# @app.post("/login")
# def login(creds:UserLoginScheme, response: Response):
#     if creds.username == "test" and creds.password == "test":
#         token = security.create_access_token(uid="12345")
#         response.set_cookie(config.JWT_ACCESS_COOKIE_NAME, token)
#         return {"access_token":token}
#     raise HTTPException(status_code=401, detail="Incorrect username or password")

# @app.get("/protected",dependencies=[Depends(security.access_token_required)])
# def protected():
#     return{"data": "TOP SECRET"} 

# import time 

# import asyncio

# from fastapi import FastAPI, BackgroundTasks

# app = FastAPI()

# def sync_task():
#     time.sleep(3)
#     print("sent to email")

# async def async_task():
#     await asyncio.sleep(3)
#     print("sent an inquiry in API")
# @app.post("/")
# async def some_route(bags_task:BackgroundTasks):
#     ...
#     # asyncio.create_task(async_task())
#     bags_task.add_task(sync_task)
#     return{"ok": True}


from typing import Annotated, Optional
from fastapi import Depends, FastAPI
from pydantic import BaseModel

app = FastAPI()


class STaskAdd(BaseModel):
    name: str 
    description: Optional[str] = None


class STask(STaskAdd):
    id: int 

tasks = []


@app.post("/tasks")
async def add_task(
        task: Annotated[STaskAdd, Depends()],
):
    tasks.append(task)
    return{"ok": True}


# @app.get("/tasks")
# def get_tasks():
#     task = Task(name = "Record a video")
#     return { "data": task}
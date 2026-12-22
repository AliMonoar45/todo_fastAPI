from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Annotated, Optional
from pydantic import BaseModel, Field
import models
from database import engine, SessionLocal
from models import Todos,Users
from fastapi.responses import JSONResponse
from router import admin, auth
from router.auth import get_current_user

app = FastAPI()


class Todo(BaseModel):
    # id: int = Field(example=101)
    title: str = Field(example="Learn FastAPI")
    description: str = Field(
        max_length=100,
        example="Complete FastAPI CRUD project and practice Pydantic models.",
    )
    priority: int = Field(gt=0, lt=6, example=3)
    completed: bool = Field(example=False)


class TodoUpdate(BaseModel):
    title: Optional[str] = Field(default=None, example="Learn FastAPI")
    description: Optional[str] = Field(
        default=None,
        max_length=100,
        example="Complete FastAPI CRUD project and practice Pydantic models.",
    )
    priority: Optional[int] = Field(default=None, gt=0, lt=6, example=3)
    completed: Optional[bool] = Field(default=None, example=False)


models.Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(admin.router)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]


@app.get("/")
def read_todos(user: user_dependency, db: db_dependency):

    if user is None:
        raise HTTPException(status_code=401, detail="Failed Authentication")

    return db.query(Todos).filter(Todos.owner_id == user.get("id")).all()


@app.get("/todo/{todo_id}")
def read_specific_todos_by_id(user: user_dependency, db: db_dependency, todo_id: int):
    specific_todo = (
        db.query(Todos)
        .filter(Todos.owner_id == user.get("id"))
        .filter(Todos.id == todo_id)
        .first()
    )

    if user is None:
        raise HTTPException(status_code=401, detail="Failed Authentication")
    if specific_todo is not None:
        return specific_todo
    else:
        raise HTTPException(status_code=404, detail="Todo not found!!!")


@app.post("/create/")
def create_todos(user: user_dependency, db: db_dependency, new_todo: Todo):

    if user is None:
        raise HTTPException(status_code=401, detail="Failed Authentication")

    todo_model = Todos(**new_todo.model_dump(), owner_id=user.get("id"))
    db.add(todo_model)
    db.commit()

    return JSONResponse(
        status_code=201, content={"message": "Todo created successfully"}
    )


@app.put("/edit/{todo_id}")
def update_specific_todos_by_id(
    user: user_dependency, db: db_dependency, todo_id: int, update_todo: TodoUpdate
):
    if user is None:
        raise HTTPException(status_code=401, detail="Failed Authentication")

    todo = (
        db.query(Todos)
        .filter(Todos.owner_id == user.get("id"))
        .filter(Todos.id == todo_id)
        .first()
    )
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo not found!!!")

    update_data = update_todo.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(todo, key, value)

    db.commit()
    return JSONResponse(
        status_code=200, content={"message": "Todo updated successfully"}
    )


@app.delete("/delete/{todo_id}")
def delete_specific_todos_by_id(user: user_dependency, db: db_dependency, todo_id: int):

    if user is None:
        raise HTTPException(status_code=401, detail="Failed Authentication")

    todo = (
        db.query(Todos)
        .filter(Todos.owner_id == user.get("id"))
        .filter(Todos.id == todo_id)
        .first()
    )
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo not found!!!")

    db.query(Todos).filter(Todos.owner_id == user.get("id")).filter(
        Todos.id == todo_id
    ).delete()

    db.commit()
    return JSONResponse(
        status_code=200, content={"message": "Todo deleted successfully"}
    )


@app.get("/user")
def get_user(user: user_dependency, db: db_dependency):

    if user is None:
        raise HTTPException(status_code=401, detail="Failed Authentication")

    return db.query(Users).filter(Users.id == user.get("id")).first()

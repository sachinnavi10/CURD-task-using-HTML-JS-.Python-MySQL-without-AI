"""FastAPI routes for the single-page user CRUD application."""

from pathlib import Path

import mysql.connector
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import db


BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="User CRUD API")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


class UserCreate(BaseModel):
    firstName: str = Field(min_length=1, max_length=100)
    lastName: str = Field(min_length=1, max_length=100)
    emailId: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=8, max_length=128)


class UserUpdate(BaseModel):
    firstName: str = Field(min_length=1, max_length=100)
    lastName: str = Field(min_length=1, max_length=100)
    emailId: str = Field(min_length=3, max_length=254)
    password: str | None = Field(default=None, min_length=8, max_length=128)


@app.exception_handler(mysql.connector.Error)
async def handle_database_error(_request, _error):
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "detail": "MySQL operation failed. Check the database setup and connection settings in db.md."
        },
    )


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/api/users")
def read_users():
    return db.list_users()


@app.get("/api/users/{user_id}")
def read_user(user_id: int):
    user = db.get_user(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.post("/api/users", status_code=status.HTTP_201_CREATED)
def add_user(user: UserCreate):
    try:
        user_id = db.create_user(
            user.firstName, user.lastName, user.emailId, user.password
        )
    except db.DuplicateEmailError:
        raise HTTPException(status_code=409, detail="That email is already in use")
    return db.get_user(user_id)


@app.put("/api/users/{user_id}")
def edit_user(user_id: int, user: UserUpdate):
    try:
        updated = db.update_user(
            user_id,
            user.firstName,
            user.lastName,
            user.emailId,
            user.password,
        )
    except db.DuplicateEmailError:
        raise HTTPException(status_code=409, detail="That email is already in use")
    if not updated:
        raise HTTPException(status_code=404, detail="User not found")
    return db.get_user(user_id)


@app.delete("/api/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_user(user_id: int):
    if not db.delete_user(user_id):
        raise HTTPException(status_code=404, detail="User not found")

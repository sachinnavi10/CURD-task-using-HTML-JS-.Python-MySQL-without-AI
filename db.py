"""Small, parameterized MySQL queries for the users table."""

import hashlib
import os
import secrets

import mysql.connector
from mysql.connector import IntegrityError


class DuplicateEmailError(Exception):
    """Raised when an email address is already registered."""


def get_connection():
    """Open one connection using environment variables or local defaults."""
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "curd_python"),
    )


def hash_password(password: str) -> str:
    """Return a salted PBKDF2 hash suitable for storing in the password column."""
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 600_000
    ).hex()
    return f"pbkdf2_sha256${salt}${digest}"


def list_users() -> list[dict]:
    connection = get_connection()
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, firstName, lastName, emailId FROM users ORDER BY id DESC"
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


def get_user(user_id: int) -> dict | None:
    connection = get_connection()
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, firstName, lastName, emailId FROM users WHERE id = %s",
            (user_id,),
        )
        return cursor.fetchone()
    finally:
        cursor.close()
        connection.close()


def create_user(first_name: str, last_name: str, email: str, password: str) -> int:
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            """
            INSERT INTO users (firstName, lastName, emailId, `password`)
            VALUES (%s, %s, %s, %s)
            """,
            (first_name, last_name, email, hash_password(password)),
        )
        connection.commit()
        return cursor.lastrowid
    except IntegrityError as error:
        if error.errno == 1062:
            raise DuplicateEmailError from error
        raise
    finally:
        cursor.close()
        connection.close()


def update_user(
    user_id: int,
    first_name: str,
    last_name: str,
    email: str,
    password: str | None,
) -> bool:
    connection = get_connection()
    try:
        cursor = connection.cursor()
        if password:
            cursor.execute(
                """
                UPDATE users
                SET firstName = %s, lastName = %s, emailId = %s, `password` = %s
                WHERE id = %s
                """,
                (first_name, last_name, email, hash_password(password), user_id),
            )
        else:
            cursor.execute(
                """
                UPDATE users
                SET firstName = %s, lastName = %s, emailId = %s
                WHERE id = %s
                """,
                (first_name, last_name, email, user_id),
            )
        changed = cursor.rowcount > 0
        if not changed:
            cursor.execute("SELECT id FROM users WHERE id = %s", (user_id,))
            changed = cursor.fetchone() is not None
        connection.commit()
        return changed
    except IntegrityError as error:
        if error.errno == 1062:
            raise DuplicateEmailError from error
        raise
    finally:
        cursor.close()
        connection.close()


def delete_user(user_id: int) -> bool:
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        connection.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        connection.close()

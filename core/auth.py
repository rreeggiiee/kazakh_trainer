import re

import psycopg2
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from core.db import run_sql

ph = PasswordHasher()


def hash_password(password):
    return ph.hash(password)


def check_password(password, saved):
    try:
        return ph.verify(saved, password)
    except (VerificationError, InvalidHashError):
        return False


def check_data(login, password, name):
    if not re.fullmatch(r"[a-z0-9_]{3,30}", login):
        return "Логин должен быть от 3 до 30 символов: латинские буквы, цифры или знак _"
    if len(password) < 6:
        return "Пароль должен быть не короче 6 символов"
    if not name.strip():
        return "Введите имя"
    if len(name.strip()) > 100:
        return "Имя должно быть не длиннее 100 символов"
    return None


def register(login, password, name):
    login = login.strip().lower()
    error = check_data(login, password, name)
    if error:
        return error
    try:
        run_sql(
            "INSERT INTO users (login, password_hash, name) VALUES (%s, %s, %s)",
            (login, hash_password(password), name.strip()),
        )
    except psycopg2.errors.UniqueViolation:
        return "Этот логин уже занят, выберите другой"
    return None


def login_user(login, password):
    row = run_sql(
        "SELECT id, name, password_hash, to_char(created_at, 'DD.MM.YYYY') FROM users WHERE login = %s",
        (login.strip().lower(),),
        "one",
    )
    if row and check_password(password, row[2]):
        return {"id": row[0], "name": row[1], "created_at": row[3]}
    return None

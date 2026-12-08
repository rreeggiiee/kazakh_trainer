import hashlib
import hmac
import re
import secrets

import psycopg2

from db import run_sql


def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 100_000)
    return salt + "$" + digest.hex()


def check_password(password, saved):
    salt = saved.split("$")[0]
    return hmac.compare_digest(hash_password(password, salt), saved)


def check_data(login, password, name):
    if not re.fullmatch(r"[a-z0-9_]{3,30}", login):
        return "Логин: от 3 до 30 символов, только латинские буквы, цифры и _"
    if len(password) < 6:
        return "Пароль должен быть не короче 6 символов"
    if not name.strip():
        return "Имя не может быть пустым"
    if len(name.strip()) > 100:
        return "Имя не длиннее 100 символов"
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
        return "Такой логин уже занят"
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

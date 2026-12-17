import re

from werkzeug.security import generate_password_hash
from werkzeug.security import check_password_hash

from database import get_connection


def register_user(full_name, email, password, role):
    """Регистрирует нового пользователя."""

    full_name = full_name.strip()
    email = email.strip().lower()

    if not full_name or len(full_name) > 150:
        return False, "Введите корректное имя"

    if len(email) > 254 or not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", email
    ):
        return False, "Некорректная электронная почта"

    if len(password) < 8 or len(password) > 128:
        return False, "Пароль должен содержать от 8 до 128 символов"

    if role not in ("student", "teacher"):
        return False, "Некорректная роль пользователя"

    # Хеширование пароля
    password_hash = generate_password_hash(password)

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO users (
                    full_name,
                    email,
                    password_hash,
                    role
                )
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (email) DO NOTHING
                RETURNING id
                """,
                (full_name, email, password_hash, role)
            )

            user = cursor.fetchone()

            if user is None:
                return False, "Пользователь с такой почтой уже существует"

    return True, "Регистрация прошла успешно"


def authenticate_user(email, password):
    """Проверяет учётные данные пользователя."""

    email = email.strip().lower()

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, full_name, email, password_hash, role
                FROM users
                WHERE email = %s
                """,
                (email,)
            )

            user = cursor.fetchone()

    if user is None:
        return None

    if not check_password_hash(user["password_hash"], password):
        return None

    return user


def get_user_by_id(user_id):
    """Получает пользователя по идентификатору."""

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, full_name, email, role
                FROM users
                WHERE id = %s
                """,
                (user_id,)
            )

            user = cursor.fetchone()

    return user
"""Заведение учётной записи редактора администратором.

Запуск в контейнере API:
    docker compose exec api python -m scripts.create_user <логин>

Альтернатива — вкладка «Регистрация» в витрине (на публичном сервере нужен инвайт-код).
Пароль запрашивается интерактивно и не остаётся ни в аргументах команды, ни в истории оболочки.
"""
import getpass
import sys

from sqlmodel import Session

from auth.hash_password import hash_password
from database.database import engine
from models.user import User
from services.crud.user import create_user, get_user_by_username

MIN_LENGTH = 8


def add_user(username: str, password: str) -> None:
    with Session(engine) as session:
        if get_user_by_username(username, session):
            raise SystemExit(f"Редактор '{username}' уже существует — пароль меняют scripts.set_password")
        user = create_user(User(username=username, hashed_password=hash_password(password)), session)
    print(f"Создан редактор '{username}' (id={user.id})")


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Использование: python -m scripts.create_user <логин>")

    password = getpass.getpass("Пароль: ")
    if len(password) < MIN_LENGTH:
        raise SystemExit(f"Пароль короче {MIN_LENGTH} символов — придумайте длиннее")
    if password != getpass.getpass("Повторите пароль: "):
        raise SystemExit("Пароли не совпали")

    add_user(sys.argv[1], password)


if __name__ == "__main__":
    main()

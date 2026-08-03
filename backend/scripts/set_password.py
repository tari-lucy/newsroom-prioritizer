"""Смена пароля редактора.

Запуск в контейнере API:
    docker compose exec api python -m scripts.set_password <логин>

Пароль запрашивается интерактивно и не остаётся ни в аргументах команды, ни в истории оболочки.
"""
import getpass
import sys

from sqlmodel import Session

from auth.hash_password import hash_password
from database.database import engine
from services.crud.user import get_user_by_username

MIN_LENGTH = 8


def set_password(username: str, password: str) -> None:
    with Session(engine) as session:
        user = get_user_by_username(username, session)
        if user is None:
            raise SystemExit(f"Редактор '{username}' не найден")
        user.hashed_password = hash_password(password)
        session.add(user)
        session.commit()
    print(f"Пароль редактора '{username}' изменён")


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Использование: python -m scripts.set_password <логин>")

    password = getpass.getpass("Новый пароль: ")
    if len(password) < MIN_LENGTH:
        raise SystemExit(f"Пароль короче {MIN_LENGTH} символов — придумайте длиннее")
    if password != getpass.getpass("Повторите пароль: "):
        raise SystemExit("Пароли не совпали")

    set_password(sys.argv[1], password)


if __name__ == "__main__":
    main()

# PROJECT_ROOT - Определяет корневую папку проекта
# DATABASE_PATH - Путь к файлу базы данных
# SCHEMA_PATH - Путь к SQL-схеме
# get_connection() - Подключается к SQLite
# initialize_database() - Создаёт таблицы и индексы
# connection.close() - Закрывает подключение

import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "data" / "sportdiary.db"
SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def get_connection() -> sqlite3.Connection:
    """Создаёт подключение к базе данных."""
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database() -> None:
    """Инициализирует структуру базы данных."""
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    connection = get_connection()
    try:
        connection.executescript(schema)
        connection.commit()
    finally:
        connection.close()

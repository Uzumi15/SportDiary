import sqlite3
from pathlib import Path

import pytest

from app.database import connection as db_connection
from app.database.repository import (
    ExerciseRepository,
    WorkoutExerciseRepository,
    WorkoutRepository,
)
from app.models import Exercise, Workout, WorkoutExercise


def test_initialize_database_creates_file_and_tables(isolated_database: Path) -> None:
    assert isolated_database.exists()
    with db_connection.get_connection() as conn:
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
        tables = {row["name"] for row in rows}
    assert {"exercises", "workouts", "workout_exercises"}.issubset(tables)


def test_initialize_database_is_idempotent(isolated_database: Path) -> None:
    db_connection.initialize_database()
    assert isolated_database.exists()


def test_foreign_keys_enabled() -> None:
    with db_connection.get_connection() as conn:
        fk = conn.execute("PRAGMA foreign_keys").fetchone()[0]
    assert fk == 1


def test_unique_exercise_name_constraint() -> None:
    repo = ExerciseRepository()
    repo.create(Exercise(name="Жим лёжа", category="Грудь"))
    with pytest.raises(sqlite3.IntegrityError):
        repo.create(Exercise(name="Жим лёжа", category="Грудь"))


def test_foreign_key_prevents_invalid_workout_exercise() -> None:
    item_repo = WorkoutExerciseRepository()
    with pytest.raises(sqlite3.IntegrityError):
        item_repo.create(WorkoutExercise(workout_id=999, exercise_id=999, sets=3))


def test_cascade_delete_workout_removes_workout_exercises() -> None:
    ex_repo = ExerciseRepository()
    w_repo = WorkoutRepository()
    item_repo = WorkoutExerciseRepository()

    ex_id = ex_repo.create(Exercise(name="Приседания", category="Ноги"))
    w_id = w_repo.create(Workout(title="Ноги", date="2026-12-20"))
    item_id = item_repo.create(
        WorkoutExercise(workout_id=w_id, exercise_id=ex_id, sets=4, reps=10)
    )

    assert w_repo.delete(w_id) is True
    assert item_repo.get_by_id(item_id) is None


def test_restrict_delete_used_exercise() -> None:
    ex_repo = ExerciseRepository()
    w_repo = WorkoutRepository()
    item_repo = WorkoutExerciseRepository()

    ex_id = ex_repo.create(Exercise(name="Становая тяга", category="Спина"))
    w_id = w_repo.create(Workout(title="Спина", date="2026-12-21"))
    item_repo.create(WorkoutExercise(workout_id=w_id, exercise_id=ex_id, sets=3))

    with pytest.raises(sqlite3.IntegrityError):
        ex_repo.delete(ex_id)


def test_production_database_not_modified() -> None:
    assert db_connection.DATABASE_PATH.name == "test_sportdiary.db"

from pathlib import Path

import pytest

from app.database import connection as db_connection
from app.services import ExerciseService, StatisticsService, WorkoutService


@pytest.fixture(autouse=True)
def isolated_database(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """Перенаправляет подключение БД на временный SQLite-файл для каждого теста."""
    test_db_path = tmp_path / "test_sportdiary.db"
    monkeypatch.setattr(db_connection, "DATABASE_PATH", test_db_path)
    db_connection.initialize_database()
    return test_db_path


@pytest.fixture
def exercise_service() -> ExerciseService:
    """Возвращает экземпляр ExerciseService, работающий с временной БД."""
    return ExerciseService()


@pytest.fixture
def workout_service() -> WorkoutService:
    """Возвращает экземпляр WorkoutService, работающий с временной БД."""
    return WorkoutService()


@pytest.fixture
def statistics_service(
    workout_service: WorkoutService,
    exercise_service: ExerciseService,
) -> StatisticsService:
    """Возвращает экземпляр StatisticsService."""
    return StatisticsService(
        workout_service=workout_service,
        exercise_service=exercise_service,
    )

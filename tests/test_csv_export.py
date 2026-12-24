import csv
from pathlib import Path
from unittest.mock import patch

import pytest

from app.models import Workout
from app.services import ExerciseService, WorkoutService
from app.utils.csv_export import (
    CSV_HEADERS,
    _safe_cell,
    build_export_records,
    default_filename,
    export_to_csv,
)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (None, ""),
        (42, 42),
        ("Обычный текст", "Обычный текст"),
        ("=SUM(A1:A2)", "'=SUM(A1:A2)"),
        ("  +10", "'  +10"),
        ("-test", "'-test"),
        ("@cmd", "'@cmd"),
        ("\tvalue", "'\tvalue"),
    ],
)
def test_safe_cell(raw: object, expected: object) -> None:
    assert _safe_cell(raw) == expected


def test_build_export_records_with_and_without_exercises(
    workout_service: WorkoutService,
    exercise_service: ExerciseService,
) -> None:
    ex = exercise_service.create_exercise("Жим", "Грудь")
    w1 = workout_service.create_workout("Тренировка 1", "2026-12-20", "Заметка 1")
    w2 = workout_service.create_workout("Пустая тренировка", "2026-12-21", "")
    assert ex.id and w1.id and w2.id

    workout_service.add_exercise(w1.id, ex.id, sets=3, reps=10, weight=70.0)

    records = build_export_records(workout_service, exercise_service)
    assert len(records) == 2
    assert records[0]["title"] == "Пустая тренировка"
    assert records[0]["exercise"] == ""
    assert records[1]["title"] == "Тренировка 1"
    assert records[1]["exercise"] == "Жим"
    assert records[1]["weight"] == 70.0


def test_build_export_records_missing_workout_id_raises(
    workout_service: WorkoutService,
    exercise_service: ExerciseService,
) -> None:
    unsaved = Workout(id=None, title="Без ID", date="2026-12-20")
    with pytest.raises(ValueError, match="не имеет идентификатора"):
        build_export_records(workout_service, exercise_service, [unsaved])


def test_export_to_csv_empty_records(tmp_path: Path) -> None:
    success, msg = export_to_csv([], tmp_path / "empty.csv")
    assert success is False
    assert "Нет данных" in msg


def test_export_to_csv_success(tmp_path: Path) -> None:
    file_path = tmp_path / "export.csv"
    records = [
        {
            "date": "2026-12-24",
            "title": "Силовая",
            "exercise": "Присед",
            "category": "Ноги",
            "sets": 4,
            "reps": 8,
            "duration": None,
            "weight": 100.0,
            "notes": "=dangerous",
        }
    ]

    success, saved_path = export_to_csv(records, file_path)
    assert success is True
    assert Path(saved_path).exists()

    with file_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f, delimiter=";"))

    assert rows[0] == CSV_HEADERS
    assert rows[1] == [
        "2026-12-24",
        "Силовая",
        "Присед",
        "Ноги",
        "4",
        "8",
        "",
        "100.0",
        "'=dangerous",
    ]


def test_export_to_csv_permission_error(tmp_path: Path) -> None:
    records = [{"date": "2026-12-24", "title": "Тест"}]
    with patch.object(Path, "open", side_effect=PermissionError("Locked")):
        success, msg = export_to_csv(records, tmp_path / "locked.csv")
    assert success is False
    assert "Нет доступа к файлу" in msg


def test_default_filename_format() -> None:
    name = default_filename()
    assert name.startswith("workouts_")
    assert name.endswith(".csv")

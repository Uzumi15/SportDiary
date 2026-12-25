"""Модуль экспорта истории тренировок SportDiary в CSV."""

import csv
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path

from app.models import Workout
from app.services import ExerciseService, WorkoutService

CSV_HEADERS = [
    "Дата",
    "Название тренировки",
    "Упражнение",
    "Категория",
    "Подходы",
    "Повторения",
    "Длительность (сек)",
    "Вес (кг)",
    "Заметки",
]

ExportResult = tuple[bool, str]


def _safe_cell(value: object) -> object:
    """Подготавливает значение для безопасного экспорта в CSV."""
    if value is None:
        return ""

    if isinstance(value, str):
        if value.lstrip().startswith(("=", "+", "-", "@")):
            return "'" + value

        if value.startswith(("\t", "\r", "\n")):
            return "'" + value

    return value


def build_export_records(
    workout_service: WorkoutService,
    exercise_service: ExerciseService,
    workouts: Sequence[Workout] | None = None,
) -> list[dict[str, object]]:
    """Формирует записи для экспорта через сервисный слой."""
    records: list[dict[str, object]] = []

    if workouts is None:
        workouts = workout_service.get_all_workouts()

    exercises = {
        exercise.id: exercise for exercise in exercise_service.get_all_exercises()
    }

    for workout in workouts:
        if workout.id is None:
            raise ValueError("Тренировка не имеет идентификатора")

        items = workout_service.get_workout_exercises(workout.id)

        if not items:
            records.append(
                {
                    "date": workout.date,
                    "title": workout.title,
                    "exercise": "",
                    "category": "",
                    "sets": None,
                    "reps": None,
                    "duration": None,
                    "weight": None,
                    "notes": workout.notes,
                }
            )
            continue

        for item in items:
            exercise = exercises.get(item.exercise_id)

            if exercise is None:
                raise ValueError(f"Упражнение с ID {item.exercise_id} не найдено")

            records.append(
                {
                    "date": workout.date,
                    "title": workout.title,
                    "exercise": exercise.name,
                    "category": exercise.category,
                    "sets": item.sets,
                    "reps": item.reps,
                    "duration": item.duration,
                    "weight": item.weight,
                    "notes": workout.notes,
                }
            )

    return records


def export_to_csv(
    records: Sequence[dict[str, object]],
    filepath: str | Path,
) -> ExportResult:
    """Экспортирует подготовленные записи в CSV-файл."""
    if not records:
        return False, "Нет данных для экспорта"

    fields = (
        "date",
        "title",
        "exercise",
        "category",
        "sets",
        "reps",
        "duration",
        "weight",
        "notes",
    )

    try:
        path = Path(filepath)

        with path.open(
            "w",
            encoding="utf-8-sig",
            newline="",
        ) as file:
            writer = csv.writer(file, delimiter=";")
            writer.writerow(CSV_HEADERS)

            for record in records:
                writer.writerow([_safe_cell(record.get(field)) for field in fields])

    except PermissionError:
        return (
            False,
            "Нет доступа к файлу. Возможно, он открыт в другой программе",
        )

    except (OSError, ValueError, csv.Error) as error:
        return False, f"Ошибка записи файла: {error}"

    return True, str(path)


def default_filename() -> str:
    """Возвращает имя файла с текущей датой и временем."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"workouts_{timestamp}.csv"

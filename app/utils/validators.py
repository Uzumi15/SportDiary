"""Модуль валидации вводимых данных SportDiary."""

import math
from datetime import date

ValidationResult = tuple[bool, str]

DATE_FORMAT = "YYYY-MM-DD"
MIN_DURATION = 1


def validate_title(title: object) -> ValidationResult:
    """Проверяет название тренировки."""
    if not isinstance(title, str) or not title.strip():
        return False, "Название тренировки не может быть пустым"

    return True, ""


def validate_date(date_str: object) -> ValidationResult:
    """Проверяет дату в формате YYYY-MM-DD."""
    if not isinstance(date_str, str) or not date_str.strip():
        return False, "Дата не может быть пустой"

    value = date_str.strip()

    try:
        parsed_date = date.fromisoformat(value)
    except ValueError:
        return False, f"Неверная дата. Ожидается формат {DATE_FORMAT}"

    if parsed_date.isoformat() != value:
        return False, f"Ожидается формат {DATE_FORMAT}"

    return True, ""


def validate_exercise(exercise: object) -> ValidationResult:
    """Проверяет название упражнения."""
    if not isinstance(exercise, str) or not exercise.strip():
        return False, "Название упражнения не может быть пустым"

    return True, ""


def validate_category(category: object) -> ValidationResult:
    """Проверяет категорию упражнения."""
    if not isinstance(category, str) or not category.strip():
        return False, "Категория упражнения не может быть пустой"

    return True, ""


def _validate_positive_integer(
    value: object,
    field_name: str,
) -> ValidationResult:
    """Проверяет необязательное положительное целое число."""
    if value is None:
        return True, ""

    if isinstance(value, str):
        value = value.strip()

        if not value:
            return True, ""

        try:
            value = int(value)
        except ValueError:
            return False, f"{field_name}: требуется целое число"

    if type(value) is not int:
        return False, f"{field_name}: требуется целое число"

    if value <= 0:
        return False, f"{field_name}: значение должно быть больше нуля"

    return True, ""


def validate_sets(sets: object) -> ValidationResult:
    """Проверяет количество подходов."""
    return _validate_positive_integer(sets, "Подходы")


def validate_reps(reps: object) -> ValidationResult:
    """Проверяет количество повторений."""
    return _validate_positive_integer(reps, "Повторения")


def validate_duration(duration: object) -> ValidationResult:
    """Проверяет продолжительность упражнения в секундах."""
    return _validate_positive_integer(duration, "Длительность")


def validate_weight(weight: object) -> ValidationResult:
    """Проверяет вес спортивного снаряда в килограммах."""
    if weight is None:
        return True, ""

    if isinstance(weight, str):
        weight = weight.strip()

        if not weight:
            return True, ""

        try:
            weight = float(weight.replace(",", "."))
        except ValueError:
            return False, "Вес должен быть числом"

    if isinstance(weight, bool) or not isinstance(weight, (int, float)):
        return False, "Вес должен быть числом"

    try:
        if not math.isfinite(weight):
            return False, "Вес должен быть конечным числом"
    except OverflowError:
        return False, "Слишком большое значение веса"

    if weight < 0:
        return False, "Вес не может быть отрицательным"

    return True, ""


def validate_notes(notes: object) -> ValidationResult:
    """Проверяет необязательные заметки."""
    if notes is None:
        return True, ""

    if not isinstance(notes, str):
        return False, "Заметки должны быть строкой"

    return True, ""


def validate_description(description: object) -> ValidationResult:
    """Проверяет необязательное описание упражнения."""
    if description is None:
        return True, ""

    if not isinstance(description, str):
        return False, "Описание должно быть строкой"

    return True, ""


def validate_workout(
    data: dict[str, object],
) -> tuple[bool, dict[str, str]]:
    """Выполняет комплексную проверку тренировки."""
    errors: dict[str, str] = {}

    checks = {
        "title": validate_title,
        "date": validate_date,
        "notes": validate_notes,
    }

    for field, validator in checks.items():
        ok, message = validator(data.get(field))

        if not ok:
            errors[field] = message

    return not errors, errors


def validate_exercise_data(
    data: dict[str, object],
) -> tuple[bool, dict[str, str]]:
    """Выполняет комплексную проверку упражнения."""
    errors: dict[str, str] = {}

    checks = {
        "name": validate_exercise,
        "category": validate_category,
        "description": validate_description,
    }

    for field, validator in checks.items():
        ok, message = validator(data.get(field))

        if not ok:
            errors[field] = message

    return not errors, errors


def validate_workout_exercise(
    data: dict[str, object],
) -> tuple[bool, dict[str, str]]:
    """Проверяет параметры упражнения в тренировке."""
    errors: dict[str, str] = {}

    checks = {
        "sets": validate_sets,
        "reps": validate_reps,
        "duration": validate_duration,
        "weight": validate_weight,
    }

    for field, validator in checks.items():
        ok, message = validator(data.get(field))

        if not ok:
            errors[field] = message

    return not errors, errors

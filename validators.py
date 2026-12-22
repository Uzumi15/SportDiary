# validators.py
"""
Модуль проверки вводимых данных.
Содержит функции валидации полей записи о тренировке.
"""

from datetime import datetime

# Допустимые виды тренировок
ALLOWED_EXERCISES = [
    "Бег",
    "Ходьба",
    "Велосипед",
    "Плавание",
    "Силовая тренировка",
    "Йога",
    "Растяжка",
    "Другое",
]

DATE_FORMAT = "%Y-%m-%d"
MIN_DURATION = 1
MAX_DURATION = 600  # 10 часов
MIN_CALORIES = 0
MAX_CALORIES = 10000
MAX_NOTES_LEN = 500


def validate_date(date_str):
    """Проверяет дату в формате YYYY-MM-DD."""
    if not date_str or not date_str.strip():
        return False, "Дата не может быть пустой"
    try:
        dt = datetime.strptime(date_str.strip(), DATE_FORMAT)
    except ValueError:
        return False, f"Неверный формат даты. Ожидается {DATE_FORMAT}"
    if dt.date() > datetime.today().date():
        return False, "Дата не может быть в будущем"
    return True, ""


def validate_exercise(exercise):
    """Проверяет вид тренировки."""
    if not exercise or not exercise.strip():
        return False, "Вид тренировки не может быть пустым"
    if exercise.strip() not in ALLOWED_EXERCISES:
        return (
            False,
            f"Неизвестный вид тренировки. Допустимо: {', '.join(ALLOWED_EXERCISES)}",
        )
    return True, ""


def validate_duration(duration_str):
    """Проверяет длительность в минутах."""
    if not duration_str or not str(duration_str).strip():
        return False, "Длительность не может быть пустой"
    try:
        duration = int(str(duration_str).strip())
    except ValueError:
        return False, "Длительность должна быть целым числом"
    if not (MIN_DURATION <= duration <= MAX_DURATION):
        return (
            False,
            f"Длительность должна быть от {MIN_DURATION} до {MAX_DURATION} минут",
        )
    return True, ""


def validate_calories(calories_str):
    """Проверяет количество калорий."""
    if not calories_str or not str(calories_str).strip():
        return False, "Калории не могут быть пустыми"
    try:
        calories = int(str(calories_str).strip())
    except ValueError:
        return False, "Калории должны быть целым числом"
    if not (MIN_CALORIES <= calories <= MAX_CALORIES):
        return False, f"Калории должны быть от {MIN_CALORIES} до {MAX_CALORIES}"
    return True, ""


def validate_notes(notes):
    """Проверяет заметки (необязательное поле)."""
    if notes is None:
        return True, ""
    if not isinstance(notes, str):
        return False, "Заметки должны быть строкой"
    if len(notes) > MAX_NOTES_LEN:
        return False, f"Заметки не должны превышать {MAX_NOTES_LEN} символов"
    return True, ""


def validate_workout(data):
    """
    Проверяет всю запись о тренировке.
    data: dict с ключами date, exercise, duration, calories, notes.
    Возвращает (bool, dict_errors) или (True, {}).
    """
    errors = {}
    checks = {
        "date": validate_date,
        "exercise": validate_exercise,
        "duration": validate_duration,
        "calories": validate_calories,
        "notes": validate_notes,
    }
    for field, validator in checks.items():
        ok, msg = validator(data.get(field, ""))
        if not ok:
            errors[field] = msg
    return (len(errors) == 0), errors

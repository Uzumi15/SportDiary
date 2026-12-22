# csv_export.py
"""
Модуль экспорта истории тренировок в CSV-файл.
"""

import csv
from datetime import datetime

CSV_HEADERS = ["Дата", "Вид тренировки", "Длительность (мин)", "Калории", "Заметки"]


def export_to_csv(records, filepath):
    """
    Экспортирует список записей о тренировках в CSV-файл.
    records: список словарей с ключами date, exercise, duration, calories, notes.
    filepath: путь к файлу.
    Возвращает (True, путь) при успехе или (False, сообщение_об_ошибке).
    """
    if not records:
        return False, "Нет данных для экспорта"

    try:
        # utf-8-sig — BOM для корректного открытия в Excel
        with open(filepath, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(CSV_HEADERS)
            for r in records:
                writer.writerow(
                    [
                        r.get("date", ""),
                        r.get("exercise", ""),
                        r.get("duration", ""),
                        r.get("calories", ""),
                        (r.get("notes", "") or "").replace("\n", " "),
                    ]
                )
    except PermissionError:
        return False, "Нет доступа к файлу. Возможно, он открыт в другой программе"
    except OSError as e:
        return False, f"Ошибка записи файла: {e}"

    return True, filepath


def default_filename():
    """Возвращает имя файла по умолчанию с текущей датой."""
    return f"workouts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

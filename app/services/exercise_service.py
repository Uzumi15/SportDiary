# create_exercise() - Создать упражнение
# get_exercise() - Получить упражнение по ID
# get_all_exercises() - Получить весь каталог
# update_exercise() - Редактировать упражнение
# delete_exercise() - Удалить упражнение
# search_exercises() - Поиск по каталогу
# get_by_category() - Фильтрация по категории
# _check_duplicate() - Внутренняя проверка дубликатов

import sqlite3

from app.database.repository import ExerciseRepository
from app.models import Exercise


class ExerciseService:
    """Сервис управления каталогом упражнений."""

    def __init__(
        self,
        repository: ExerciseRepository | None = None,
    ) -> None:
        self.repository = repository if repository is not None else ExerciseRepository()

    def create_exercise(
        self,
        name: str,
        category: str,
        description: str = "",
    ) -> Exercise:
        name = name.strip()
        category = category.strip()
        description = description.strip()
        if not name:
            raise ValueError("Название упражнения не может быть пустым.")
        if not category:
            raise ValueError("Категория не может быть пустой.")
        self._check_duplicate(name)
        exercise = Exercise(
            name=name,
            category=category,
            description=description,
        )
        try:
            exercise.id = self.repository.create(exercise)
        except sqlite3.IntegrityError as error:
            raise ValueError("Не удалось создать упражнение.") from error
        return exercise

    def get_exercise(self, exercise_id: int) -> Exercise:
        exercise = self.repository.get_by_id(exercise_id)
        if exercise is None:
            raise ValueError("Упражнение не найдено.")
        return exercise

    def get_all_exercises(self) -> list[Exercise]:
        return self.repository.get_all()

    def update_exercise(
        self,
        exercise_id: int,
        name: str,
        category: str,
        description: str = "",
    ) -> Exercise:
        exercise = self.get_exercise(exercise_id)
        name = name.strip()
        category = category.strip()
        description = description.strip()
        if not name:
            raise ValueError("Название упражнения не может быть пустым.")
        if not category:
            raise ValueError("Категория не может быть пустой.")
        self._check_duplicate(name, exercise_id)
        exercise.name = name
        exercise.category = category
        exercise.description = description
        try:
            updated = self.repository.update(exercise)
        except sqlite3.IntegrityError as error:
            raise ValueError("Не удалось обновить упражнение.") from error
        if not updated:
            raise ValueError("Упражнение не найдено.")
        return exercise

    def delete_exercise(self, exercise_id: int) -> bool:
        try:
            deleted = self.repository.delete(exercise_id)
        except sqlite3.IntegrityError as error:
            raise ValueError(
                "Нельзя удалить упражнение, которое используется в тренировках."
            ) from error
        if not deleted:
            raise ValueError("Упражнение не найдено.")
        return True

    def search_exercises(self, query: str) -> list[Exercise]:
        query = query.strip().casefold()
        return [
            exercise
            for exercise in self.repository.get_all()
            if query in exercise.name.casefold()
            or query in exercise.category.casefold()
            or query in exercise.description.casefold()
        ]

    def get_by_category(self, category: str) -> list[Exercise]:
        category = category.strip().casefold()
        return [
            exercise
            for exercise in self.repository.get_all()
            if exercise.category.casefold() == category
        ]

    def _check_duplicate(
        self,
        name: str,
        exclude_id: int | None = None,
    ) -> None:
        for exercise in self.repository.get_all():
            if (
                exercise.name.casefold() == name.casefold()
                and exercise.id != exclude_id
            ):
                raise ValueError("Упражнение с таким названием уже существует.")

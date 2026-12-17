import math
import sqlite3
from datetime import date

from app.database.repository import (
    ExerciseRepository,
    WorkoutExerciseRepository,
    WorkoutRepository,
)
from app.models import Workout, WorkoutExercise


class WorkoutService:
    """Сервис управления тренировками."""

    def __init__(
        self,
        workout_repository: WorkoutRepository | None = None,
        exercise_repository: ExerciseRepository | None = None,
        item_repository: WorkoutExerciseRepository | None = None,
    ) -> None:
        self.workout_repository = (
            workout_repository
            if workout_repository is not None
            else WorkoutRepository()
        )
        self.exercise_repository = (
            exercise_repository
            if exercise_repository is not None
            else ExerciseRepository()
        )
        self.item_repository = (
            item_repository
            if item_repository is not None
            else WorkoutExerciseRepository()
        )

    # Workout management

    def create_workout(
        self,
        title: str,
        workout_date: str,
        notes: str = "",
    ) -> Workout:
        title = title.strip()
        notes = notes.strip()
        self._validate_workout(title, workout_date)
        workout = Workout(
            title=title,
            date=workout_date,
            notes=notes,
        )
        workout.id = self.workout_repository.create(workout)
        return workout

    def get_workout(self, workout_id: int) -> Workout:
        workout = self.workout_repository.get_by_id(workout_id)
        if workout is None:
            raise ValueError("Тренировка не найдена.")
        return workout

    def get_all_workouts(self) -> list[Workout]:
        return self.workout_repository.get_all()

    def update_workout(
        self,
        workout_id: int,
        title: str,
        workout_date: str,
        notes: str = "",
    ) -> Workout:
        workout = self.get_workout(workout_id)
        title = title.strip()
        notes = notes.strip()
        self._validate_workout(title, workout_date)
        workout.title = title
        workout.date = workout_date
        workout.notes = notes
        if not self.workout_repository.update(workout):
            raise ValueError("Тренировка не найдена.")
        return workout

    def delete_workout(self, workout_id: int) -> bool:
        if not self.workout_repository.delete(workout_id):
            raise ValueError("Тренировка не найдена.")
        return True

    # Search and filtering

    def search_workouts(self, query: str) -> list[Workout]:
        query = query.strip().casefold()
        return [
            workout
            for workout in self.get_all_workouts()
            if query in workout.title.casefold() or query in workout.notes.casefold()
        ]

    def filter_by_date(
        self,
        start_date: str,
        end_date: str,
    ) -> list[Workout]:
        start = self._validate_date(start_date)
        end = self._validate_date(end_date)
        if start > end:
            raise ValueError("Начальная дата не может быть позже конечной.")
        return [
            workout
            for workout in self.get_all_workouts()
            if start <= date.fromisoformat(workout.date) <= end
        ]

    def filter_by_category(self, category: str) -> list[Workout]:
        category = category.strip().casefold()
        exercise_ids = {
            exercise.id
            for exercise in self.exercise_repository.get_all()
            if exercise.category.casefold() == category
        }
        return [
            workout
            for workout in self.get_all_workouts()
            if any(
                item.exercise_id in exercise_ids
                for item in self.item_repository.get_by_workout(workout.id)
            )
        ]

    # Workout exercises
    def add_exercise(
        self,
        workout_id: int,
        exercise_id: int,
        sets: int | None = None,
        reps: int | None = None,
        duration: int | None = None,
        weight: float | None = None,
    ) -> WorkoutExercise:
        self.get_workout(workout_id)
        if self.exercise_repository.get_by_id(exercise_id) is None:
            raise ValueError("Упражнение не найдено.")
        self._validate_metrics(sets, reps, duration, weight)
        item = WorkoutExercise(
            workout_id=workout_id,
            exercise_id=exercise_id,
            sets=sets,
            reps=reps,
            duration=duration,
            weight=weight,
        )
        try:
            item.id = self.item_repository.create(item)
        except sqlite3.IntegrityError as error:
            raise ValueError("Не удалось добавить упражнение.") from error
        return item

    def get_workout_exercises(
        self,
        workout_id: int,
    ) -> list[WorkoutExercise]:
        self.get_workout(workout_id)
        return self.item_repository.get_by_workout(workout_id)

    def update_workout_exercise(
        self,
        item_id: int,
        sets: int | None = None,
        reps: int | None = None,
        duration: int | None = None,
        weight: float | None = None,
    ) -> WorkoutExercise:
        item = self.item_repository.get_by_id(item_id)
        if item is None:
            raise ValueError("Запись упражнения не найдена.")
        self._validate_metrics(sets, reps, duration, weight)
        item.sets = sets
        item.reps = reps
        item.duration = duration
        item.weight = weight
        if not self.item_repository.update(item):
            raise ValueError("Запись упражнения не найдена.")
        return item

    def remove_exercise(self, item_id: int) -> bool:
        if not self.item_repository.delete(item_id):
            raise ValueError("Запись упражнения не найдена.")
        return True

    # Internal validation

    @staticmethod
    def _validate_date(value: str) -> date:
        try:
            parsed = date.fromisoformat(value)
        except (ValueError, TypeError) as error:
            raise ValueError("Дата должна иметь формат YYYY-MM-DD.") from error
        if parsed.isoformat() != value:
            raise ValueError("Дата должна иметь формат YYYY-MM-DD.")
        return parsed

    @classmethod
    def _validate_workout(
        cls,
        title: str,
        workout_date: str,
    ) -> None:
        if not title:
            raise ValueError("Название тренировки не может быть пустым.")
        cls._validate_date(workout_date)

    @staticmethod
    def _validate_metrics(
        sets: int | None,
        reps: int | None,
        duration: int | None,
        weight: float | None,
    ) -> None:
        for name, value in (
            ("Подходы", sets),
            ("Повторения", reps),
            ("Продолжительность", duration),
        ):
            if value is not None and (type(value) is not int or value <= 0):
                raise ValueError(f"{name}: требуется положительное целое число.")

        if weight is not None and (
            type(weight) not in (int, float) or not math.isfinite(weight) or weight < 0
        ):
            raise ValueError(
                "Вес оборудования должен быть конечным неотрицательным числом."
            )

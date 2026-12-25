from collections import Counter

from app.models import Workout
from app.services.exercise_service import ExerciseService
from app.services.workout_service import WorkoutService


class StatisticsService:
    """Сервис расчёта сводной статистики по тренировкам."""

    def __init__(
        self,
        workout_service: WorkoutService | None = None,
        exercise_service: ExerciseService | None = None,
    ) -> None:
        self.workout_service = (
            workout_service if workout_service is not None else WorkoutService()
        )
        self.exercise_service = (
            exercise_service if exercise_service is not None else ExerciseService()
        )

    def get_total_workouts(self) -> int:
        """Возвращает общее количество тренировок."""
        return len(self.workout_service.get_all_workouts())

    def get_total_exercises(self) -> int:
        """Возвращает количество упражнений в каталоге."""
        return len(self.exercise_service.get_all_exercises())

    def get_total_workout_exercises(self) -> int:
        """Возвращает общее количество записей упражнений во всех тренировках."""
        total = 0

        for workout in self.workout_service.get_all_workouts():
            if workout.id is not None:
                total += len(self.workout_service.get_workout_exercises(workout.id))

        return total

    def get_total_duration(self) -> int:
        """Возвращает суммарную продолжительность всех упражнений в секундах."""
        total_seconds = 0

        for workout in self.workout_service.get_all_workouts():
            if workout.id is None:
                continue

            for item in self.workout_service.get_workout_exercises(workout.id):
                if item.duration is not None:
                    total_seconds += item.duration

        return total_seconds

    def get_most_frequent_category(self) -> str | None:
        """Возвращает наиболее частую категорию по истории тренировок."""
        distribution = self.get_category_distribution()

        if not distribution:
            return None

        return next(iter(distribution))

    def get_last_workout(self) -> Workout | None:
        """Возвращает последнюю тренировку или None, если тренировок нет."""
        workouts = self.workout_service.get_all_workouts()

        if not workouts:
            return None

        return workouts[0]

    def get_category_distribution(self) -> dict[str, int]:
        """Возвращает распределение записей по категориям без учёта регистра."""
        exercises_by_id = {
            exercise.id: exercise.category
            for exercise in self.exercise_service.get_all_exercises()
            if exercise.id is not None
        }

        counter: Counter[str] = Counter()
        category_names: dict[str, str] = {}

        for workout in self.workout_service.get_all_workouts():
            if workout.id is None:
                continue

            for item in self.workout_service.get_workout_exercises(workout.id):
                category = exercises_by_id.get(item.exercise_id)

                if not category:
                    continue

                normalized_category = category.strip().casefold()

                category_names.setdefault(
                    normalized_category,
                    category.strip(),
                )

                counter[normalized_category] += 1

        # Сортировка по частоте, затем по названию без учёта регистра.
        sorted_items = sorted(
            counter.items(),
            key=lambda pair: (-pair[1], pair[0]),
        )

        return {category_names[category]: count for category, count in sorted_items}

    def get_workouts_by_date(self) -> dict[str, int]:
        """Возвращает количество тренировок по датам."""
        workouts = self.workout_service.get_all_workouts()

        counter: Counter[str] = Counter(workout.date for workout in workouts)

        return dict(sorted(counter.items()))

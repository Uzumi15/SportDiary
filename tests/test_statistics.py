from app.services import ExerciseService, StatisticsService, WorkoutService


def test_statistics_empty_database(statistics_service: StatisticsService) -> None:
    assert statistics_service.get_total_workouts() == 0
    assert statistics_service.get_total_exercises() == 0
    assert statistics_service.get_total_workout_exercises() == 0
    assert statistics_service.get_total_duration() == 0
    assert statistics_service.get_most_frequent_category() is None
    assert statistics_service.get_last_workout() is None
    assert statistics_service.get_category_distribution() == {}
    assert statistics_service.get_workouts_by_date() == {}


def test_statistics_catalog_without_workouts(
    statistics_service: StatisticsService,
    exercise_service: ExerciseService,
) -> None:
    exercise_service.create_exercise("Жим", "Грудь")
    exercise_service.create_exercise("Присед", "Ноги")

    assert statistics_service.get_total_exercises() == 2
    assert statistics_service.get_total_workouts() == 0
    assert statistics_service.get_total_workout_exercises() == 0
    assert statistics_service.get_most_frequent_category() is None
    assert statistics_service.get_category_distribution() == {}


def test_statistics_workouts_without_exercises(
    statistics_service: StatisticsService,
    workout_service: WorkoutService,
) -> None:
    workout_service.create_workout("Пустая 1", "2026-12-20")
    workout_service.create_workout("Пустая 2", "2026-12-22")

    assert statistics_service.get_total_workouts() == 2
    assert statistics_service.get_total_workout_exercises() == 0
    assert statistics_service.get_total_duration() == 0
    assert statistics_service.get_most_frequent_category() is None
    last = statistics_service.get_last_workout()
    assert last is not None
    assert last.title == "Пустая 2"


def test_statistics_full_dataset(
    statistics_service: StatisticsService,
    workout_service: WorkoutService,
    exercise_service: ExerciseService,
) -> None:
    ex_bench = exercise_service.create_exercise("Жим лёжа", "Грудь")
    ex_fly = exercise_service.create_exercise("Разводка", "Грудь")
    ex_run = exercise_service.create_exercise("Бег", "Кардио")
    exercise_service.create_exercise("Планка", "Кор")  # Не используется в тренировках

    w1 = workout_service.create_workout("Утренняя", "2026-12-20")
    w2 = workout_service.create_workout("Вечерняя", "2026-12-20")
    w3 = workout_service.create_workout("Силовая", "2026-12-23")

    assert ex_bench.id and ex_fly.id and ex_run.id and w1.id and w2.id and w3.id

    workout_service.add_exercise(w1.id, ex_bench.id, sets=4, reps=10, duration=300)
    workout_service.add_exercise(w1.id, ex_fly.id, sets=3, reps=12, duration=None)
    workout_service.add_exercise(w2.id, ex_run.id, duration=1800)
    workout_service.add_exercise(w3.id, ex_bench.id, sets=5, reps=5, duration=600)

    assert statistics_service.get_total_workouts() == 3
    assert statistics_service.get_total_exercises() == 4
    assert statistics_service.get_total_workout_exercises() == 4
    assert statistics_service.get_total_duration() == 2700
    assert statistics_service.get_most_frequent_category() == "Грудь"

    last = statistics_service.get_last_workout()
    assert last is not None
    assert last.title == "Силовая"
    assert last.date == "2026-12-23"

    assert statistics_service.get_category_distribution() == {
        "Грудь": 3,
        "Кардио": 1,
    }
    assert statistics_service.get_workouts_by_date() == {
        "2026-12-20": 2,
        "2026-12-23": 1,
    }


def test_statistics_tie_breaking_category_alphabetical(
    statistics_service: StatisticsService,
    workout_service: WorkoutService,
    exercise_service: ExerciseService,
) -> None:
    ex_b = exercise_service.create_exercise("Тяга", "Спина")
    ex_a = exercise_service.create_exercise("Жим", "Грудь")
    w = workout_service.create_workout("Фулбоди", "2026-12-24")
    assert ex_b.id and ex_a.id and w.id

    workout_service.add_exercise(w.id, ex_b.id, sets=3)
    workout_service.add_exercise(w.id, ex_a.id, sets=3)

    dist = statistics_service.get_category_distribution()
    assert list(dist.keys()) == ["Грудь", "Спина"]
    assert statistics_service.get_most_frequent_category() == "Грудь"


def test_statistics_all_durations_none(
    statistics_service: StatisticsService,
    workout_service: WorkoutService,
    exercise_service: ExerciseService,
) -> None:
    ex = exercise_service.create_exercise("Подтягивания", "Спина")
    w = workout_service.create_workout("Турник", "2026-12-24")
    assert ex.id and w.id

    workout_service.add_exercise(w.id, ex.id, sets=4, reps=10, duration=None)
    assert statistics_service.get_total_duration() == 0


def test_statistics_last_workout_same_date_returns_latest_id(
    statistics_service: StatisticsService,
    workout_service: WorkoutService,
) -> None:
    workout_service.create_workout("Первая за день", "2026-12-24")
    workout_service.create_workout("Вторая за день", "2026-12-24")

    last = statistics_service.get_last_workout()
    assert last is not None
    assert last.title == "Вторая за день"


def test_statistics_category_case_insensitive(
    statistics_service: StatisticsService,
    workout_service: WorkoutService,
    exercise_service: ExerciseService,
) -> None:
    """Категории с разным регистром должны объединяться."""
    first = exercise_service.create_exercise(
        "Жим",
        "Силовые",
    )

    second = exercise_service.create_exercise(
        "Присед",
        "силовые",
    )

    third = exercise_service.create_exercise(
        "Тяга",
        "СИЛОВЫЕ",
    )

    workout = workout_service.create_workout(
        "Тестовая тренировка",
        "2026-12-25",
    )

    assert first.id and second.id and third.id and workout.id

    workout_service.add_exercise(
        workout.id,
        first.id,
        sets=3,
    )

    workout_service.add_exercise(
        workout.id,
        second.id,
        sets=3,
    )

    workout_service.add_exercise(
        workout.id,
        third.id,
        sets=3,
    )

    distribution = statistics_service.get_category_distribution()

    assert distribution == {"Силовые": 3}
    assert statistics_service.get_most_frequent_category() == "Силовые"

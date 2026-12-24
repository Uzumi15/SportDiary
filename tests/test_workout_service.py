import pytest

from app.services import ExerciseService, WorkoutService


def test_create_workout_success(workout_service: WorkoutService) -> None:
    w = workout_service.create_workout("  Утренняя  ", "2026-12-20", "  Заметка ")
    assert w.id is not None
    assert w.title == "Утренняя"
    assert w.date == "2026-12-20"
    assert w.notes == "Заметка"


@pytest.mark.parametrize(
    ("title", "date_str"),
    [
        ("", "2026-12-20"),
        ("   ", "2026-12-20"),
        ("Тренировка", "20-12-2026"),
        ("Тренировка", "2026-02-30"),
        ("Тренировка", ""),
    ],
)
def test_create_workout_invalid_data_raises(
    workout_service: WorkoutService, title: str, date_str: str
) -> None:
    with pytest.raises(ValueError):
        workout_service.create_workout(title, date_str)


def test_get_and_update_workout(workout_service: WorkoutService) -> None:
    w = workout_service.create_workout("День 1", "2026-12-20")
    assert w.id is not None
    updated = workout_service.update_workout(w.id, "День 1 (обн)", "2026-12-21", "Ок")
    assert updated.title == "День 1 (обн)"
    assert updated.date == "2026-12-21"


def test_get_nonexistent_workout_raises(workout_service: WorkoutService) -> None:
    with pytest.raises(ValueError, match="не найдена"):
        workout_service.get_workout(999)


def test_delete_workout_success(workout_service: WorkoutService) -> None:
    w = workout_service.create_workout("Удаляемая", "2026-12-20")
    assert w.id is not None
    assert workout_service.delete_workout(w.id) is True
    with pytest.raises(ValueError):
        workout_service.delete_workout(w.id)


def test_search_workouts(workout_service: WorkoutService) -> None:
    workout_service.create_workout("Силовая грудь", "2026-12-20", "Тяжёлый вес")
    workout_service.create_workout("Кардио", "2026-12-21", "Лёгкий бег")
    found = workout_service.search_workouts("тяжёл")
    assert len(found) == 1
    assert found[0].title == "Силовая грудь"


def test_filter_by_date_success(workout_service: WorkoutService) -> None:
    workout_service.create_workout("W1", "2026-12-10")
    workout_service.create_workout("W2", "2026-12-15")
    workout_service.create_workout("W3", "2026-12-25")

    filtered = workout_service.filter_by_date("2026-12-12", "2026-12-25")
    assert [w.title for w in filtered] == ["W3", "W2"]


def test_filter_by_date_start_after_end_raises(workout_service: WorkoutService) -> None:
    with pytest.raises(ValueError, match="позже конечной"):
        workout_service.filter_by_date("2026-12-25", "2026-12-10")


def test_filter_by_category(
    workout_service: WorkoutService, exercise_service: ExerciseService
) -> None:
    ex_legs = exercise_service.create_exercise("Присед", "Ноги")
    ex_arms = exercise_service.create_exercise("Бицепс", "Руки")
    w1 = workout_service.create_workout("W1", "2026-12-20")
    w2 = workout_service.create_workout("W2", "2026-12-21")
    assert ex_legs.id and ex_arms.id and w1.id and w2.id

    workout_service.add_exercise(w1.id, ex_legs.id, sets=3, reps=10)
    workout_service.add_exercise(w2.id, ex_arms.id, sets=3, reps=12)

    res = workout_service.filter_by_category("ноги")
    assert [w.title for w in res] == ["W1"]


def test_add_update_remove_workout_exercise(
    workout_service: WorkoutService, exercise_service: ExerciseService
) -> None:
    ex = exercise_service.create_exercise("Жим", "Грудь")
    w = workout_service.create_workout("Грудь", "2026-12-20")
    assert ex.id and w.id

    item = workout_service.add_exercise(w.id, ex.id, sets=3, reps=8, weight=80.0)
    assert item.id is not None

    items = workout_service.get_workout_exercises(w.id)
    assert len(items) == 1
    assert items[0].weight == 80.0

    updated = workout_service.update_workout_exercise(
        item.id, sets=4, reps=6, duration=None, weight=85.5
    )
    assert updated.sets == 4
    assert updated.weight == 85.5

    assert workout_service.remove_exercise(item.id) is True
    assert workout_service.get_workout_exercises(w.id) == []


@pytest.mark.parametrize(
    ("sets", "reps", "duration", "weight"),
    [
        (0, 10, None, None),
        (-2, 10, None, None),
        (3, 0, None, None),
        (3, 10, -5, None),
        (3, 10, None, -1.0),
        (3, 10, None, float("nan")),
        (3, 10, None, float("inf")),
        (True, 10, None, None),
    ],
)
def test_add_exercise_invalid_metrics_raises(
    workout_service: WorkoutService,
    exercise_service: ExerciseService,
    sets: object,
    reps: object,
    duration: object,
    weight: object,
) -> None:
    ex = exercise_service.create_exercise("Тест", "Категория")
    w = workout_service.create_workout("Тест", "2026-12-20")
    assert ex.id and w.id

    with pytest.raises(ValueError):
        workout_service.add_exercise(
            w.id,
            ex.id,
            sets=sets,  # type: ignore[arg-type]
            reps=reps,  # type: ignore[arg-type]
            duration=duration,  # type: ignore[arg-type]
            weight=weight,  # type: ignore[arg-type]
        )


def test_add_exercise_missing_entities_raises(
    workout_service: WorkoutService, exercise_service: ExerciseService
) -> None:
    ex = exercise_service.create_exercise("Тест", "Категория")
    w = workout_service.create_workout("Тест", "2026-12-20")
    assert ex.id and w.id

    with pytest.raises(ValueError, match="Тренировка не найдена"):
        workout_service.add_exercise(999, ex.id, sets=3)

    with pytest.raises(ValueError, match="Упражнение не найдено"):
        workout_service.add_exercise(w.id, 999, sets=3)

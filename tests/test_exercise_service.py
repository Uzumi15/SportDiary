import pytest

from app.services import ExerciseService, WorkoutService


def test_create_exercise_success(exercise_service: ExerciseService) -> None:
    ex = exercise_service.create_exercise("  Жим лёжа  ", "  Грудь ", " Базовое ")
    assert ex.id is not None
    assert ex.name == "Жим лёжа"
    assert ex.category == "Грудь"
    assert ex.description == "Базовое"


@pytest.mark.parametrize("name", ["", "   "])
def test_create_exercise_empty_name_raises(
    exercise_service: ExerciseService, name: str
) -> None:
    with pytest.raises(ValueError, match="Название упражнения"):
        exercise_service.create_exercise(name, "Грудь")


@pytest.mark.parametrize("category", ["", "   "])
def test_create_exercise_empty_category_raises(
    exercise_service: ExerciseService, category: str
) -> None:
    with pytest.raises(ValueError, match="Категория"):
        exercise_service.create_exercise("Жим", category)


def test_create_duplicate_exercise_case_insensitive_raises(
    exercise_service: ExerciseService,
) -> None:
    exercise_service.create_exercise("Подтягивания", "Спина")
    with pytest.raises(ValueError, match="уже существует"):
        exercise_service.create_exercise("подтягивания", "Спина")


def test_get_exercise_success(exercise_service: ExerciseService) -> None:
    created = exercise_service.create_exercise("Планка", "Кор")
    assert created.id is not None
    fetched = exercise_service.get_exercise(created.id)
    assert fetched.name == "Планка"


def test_get_exercise_not_found_raises(exercise_service: ExerciseService) -> None:
    with pytest.raises(ValueError, match="не найдено"):
        exercise_service.get_exercise(9999)


def test_get_all_exercises_sorted_by_name(exercise_service: ExerciseService) -> None:
    exercise_service.create_exercise("Брусья", "Грудь")
    exercise_service.create_exercise("Армейский жим", "Плечи")
    names = [e.name for e in exercise_service.get_all_exercises()]
    assert names == ["Армейский жим", "Брусья"]


def test_update_exercise_success(exercise_service: ExerciseService) -> None:
    ex = exercise_service.create_exercise("Бег", "Кардио", "Лёгкий")
    assert ex.id is not None
    updated = exercise_service.update_exercise(ex.id, "Бег трусцой", "Кардио", "30 мин")
    assert updated.name == "Бег трусцой"
    assert updated.description == "30 мин"


def test_update_exercise_same_name_allowed(exercise_service: ExerciseService) -> None:
    ex = exercise_service.create_exercise("Присед", "Ноги")
    assert ex.id is not None
    updated = exercise_service.update_exercise(ex.id, "Присед", "Ноги", "Со штангой")
    assert updated.description == "Со штангой"


def test_update_exercise_duplicate_other_id_raises(
    exercise_service: ExerciseService,
) -> None:
    exercise_service.create_exercise("Выпады", "Ноги")
    ex2 = exercise_service.create_exercise("Жим ногами", "Ноги")
    assert ex2.id is not None
    with pytest.raises(ValueError, match="уже существует"):
        exercise_service.update_exercise(ex2.id, "Выпады", "Ноги")


def test_delete_exercise_success(exercise_service: ExerciseService) -> None:
    ex = exercise_service.create_exercise("Скручивания", "Пресс")
    assert ex.id is not None
    assert exercise_service.delete_exercise(ex.id) is True
    with pytest.raises(ValueError):
        exercise_service.get_exercise(ex.id)


def test_delete_nonexistent_exercise_raises(exercise_service: ExerciseService) -> None:
    with pytest.raises(ValueError, match="не найдено"):
        exercise_service.delete_exercise(12345)


def test_delete_used_exercise_raises(
    exercise_service: ExerciseService,
    workout_service: WorkoutService,
) -> None:
    ex = exercise_service.create_exercise("Тяга блока", "Спина")
    w = workout_service.create_workout("Тренировка спины", "2026-12-22")
    assert ex.id is not None and w.id is not None
    workout_service.add_exercise(w.id, ex.id, sets=3, reps=12)

    with pytest.raises(ValueError, match="используется в тренировках"):
        exercise_service.delete_exercise(ex.id)


def test_search_exercises(exercise_service: ExerciseService) -> None:
    exercise_service.create_exercise("Жим гантелей", "Грудь", "На наклонной скамье")
    exercise_service.create_exercise("Подъём на бицепс", "Руки", "Гантели стоя")
    exercise_service.create_exercise("Планка", "Кор", "Статика")

    res = exercise_service.search_exercises("ГАНТЕЛ")
    assert len(res) == 2


def test_get_by_category(exercise_service: ExerciseService) -> None:
    exercise_service.create_exercise("Жим штанги", "Грудь")
    exercise_service.create_exercise("Разводка", "грудь")
    exercise_service.create_exercise("Присед", "Ноги")

    chest = exercise_service.get_by_category("  ГРУДЬ ")
    assert len(chest) == 2

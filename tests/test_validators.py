import pytest

from app.utils.validators import (
    validate_category,
    validate_date,
    validate_description,
    validate_duration,
    validate_exercise,
    validate_exercise_data,
    validate_notes,
    validate_reps,
    validate_sets,
    validate_title,
    validate_weight,
    validate_workout,
    validate_workout_exercise,
)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("Утренняя тренировка", True),
        ("  Зал  ", True),
        ("", False),
        ("   ", False),
        (None, False),
        (123, False),
    ],
)
def test_validate_title(value: object, expected: bool) -> None:
    ok, _ = validate_title(value)
    assert ok is expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("2026-12-24", True),
        (" 2026-01-01 ", True),
        ("2026-02-29", False),
        ("24-12-2026", False),
        ("2026/12/24", False),
        ("", False),
        (None, False),
    ],
)
def test_validate_date(value: object, expected: bool) -> None:
    ok, _ = validate_date(value)
    assert ok is expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("Жим", True),
        ("", False),
        (None, False),
    ],
)
def test_validate_exercise_and_category(value: object, expected: bool) -> None:
    assert validate_exercise(value)[0] is expected
    assert validate_category(value)[0] is expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, True),
        ("", True),
        ("   ", True),
        (1, True),
        ("10", True),
        (0, False),
        (-3, False),
        ("0", False),
        ("abc", False),
        (2.5, False),
        (True, False),
    ],
)
def test_validate_positive_integers(value: object, expected: bool) -> None:
    assert validate_sets(value)[0] is expected
    assert validate_reps(value)[0] is expected
    assert validate_duration(value)[0] is expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, True),
        ("", True),
        (0, True),
        (0.0, True),
        (75.5, True),
        ("82,5", True),
        ("60.0", True),
        (-0.1, False),
        ("-5", False),
        ("abc", False),
        (True, False),
        (float("nan"), False),
        (float("inf"), False),
    ],
)
def test_validate_weight(value: object, expected: bool) -> None:
    assert validate_weight(value)[0] is expected


def test_validate_notes_and_description() -> None:
    assert validate_notes(None)[0] is True
    assert validate_notes("Текст")[0] is True
    assert validate_notes(123)[0] is False
    assert validate_description(None)[0] is True
    assert validate_description("Описание")[0] is True
    assert validate_description([])[0] is False


def test_composite_validators() -> None:
    ok_w, err_w = validate_workout({"title": "", "date": "bad", "notes": 1})
    assert ok_w is False
    assert set(err_w.keys()) == {"title", "date", "notes"}

    ok_e, err_e = validate_exercise_data({"name": "Жим", "category": "Грудь"})
    assert ok_e is True
    assert err_e == {}

    ok_we, err_we = validate_workout_exercise({"sets": -1, "weight": -10})
    assert ok_we is False
    assert set(err_we.keys()) == {"sets", "weight"}

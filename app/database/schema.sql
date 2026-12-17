-- IF NOT EXISTS - Создание только при отсутствии таблицы
-- PRIMARY KEY - Уникальный идентификатор записи
-- FOREIGN KEY - Связь с другой таблицей
-- NOT NULL - Обязательное поле
-- UNIQUE - Запрет дублирования значений
-- DEFAULT - Значение по умолчанию
-- CHECK - Проверка допустимости значения
-- CASCADE - Каскадное удаление связанных записей
-- RESTRICT - Запрет удаления используемой записи
-- CREATE INDEX - Ускорение поиска данных

-- SportDiary Database Schema

PRAGMA foreign_keys = ON;

-- Таблица тренировок
CREATE TABLE IF NOT EXISTS workouts (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL CHECK (length(trim(title)) > 0),
    date TEXT NOT NULL,
    notes TEXT DEFAULT ''
);

-- Каталог упражнений
CREATE TABLE IF NOT EXISTS exercises (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE CHECK (length(trim(name)) > 0),
    category TEXT NOT NULL,
    description TEXT DEFAULT ''
);

-- Связь тренировок и упражнений
CREATE TABLE IF NOT EXISTS workout_exercises (
    id INTEGER PRIMARY KEY,
    workout_id INTEGER NOT NULL,
    exercise_id INTEGER NOT NULL,

    sets INTEGER CHECK (sets > 0),
    reps INTEGER CHECK (reps > 0),
    duration INTEGER CHECK (duration > 0),
    weight REAL CHECK (weight >= 0),

    FOREIGN KEY (workout_id)
        REFERENCES workouts(id)
        ON DELETE CASCADE,

    FOREIGN KEY (exercise_id)
        REFERENCES exercises(id)
        ON DELETE RESTRICT
);

-- Индексы для ускорения запросов
CREATE INDEX IF NOT EXISTS idx_workouts_date
    ON workouts(date);

CREATE INDEX IF NOT EXISTS idx_workout_exercises_workout
    ON workout_exercises(workout_id);

CREATE INDEX IF NOT EXISTS idx_workout_exercises_exercise
    ON workout_exercises(exercise_id);
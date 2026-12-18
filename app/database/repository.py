from contextlib import closing

from app.database.connection import get_connection
from app.models import Exercise, Workout, WorkoutExercise


class ExerciseRepository:
    """Репозиторий каталога упражнений."""

    def create(self, exercise: Exercise) -> int:
        with closing(get_connection()) as connection, connection:
            cursor = connection.execute(
                """
                    INSERT INTO exercises (name, category, description)
                    VALUES (?, ?, ?)
                    """,
                (
                    exercise.name,
                    exercise.category,
                    exercise.description,
                ),
            )
            return cursor.lastrowid

    def get_by_id(self, exercise_id: int) -> Exercise | None:
        with closing(get_connection()) as connection:
            row = connection.execute(
                "SELECT * FROM exercises WHERE id = ?",
                (exercise_id,),
            ).fetchone()
            return Exercise(**dict(row)) if row else None

    def get_all(self) -> list[Exercise]:
        with closing(get_connection()) as connection:
            rows = connection.execute(
                "SELECT * FROM exercises ORDER BY name"
            ).fetchall()
            return [Exercise(**dict(row)) for row in rows]

    def update(self, exercise: Exercise) -> bool:
        with closing(get_connection()) as connection, connection:
            cursor = connection.execute(
                """
                    UPDATE exercises
                    SET name = ?, category = ?, description = ?
                    WHERE id = ?
                    """,
                (
                    exercise.name,
                    exercise.category,
                    exercise.description,
                    exercise.id,
                ),
            )
            return cursor.rowcount > 0

    def delete(self, exercise_id: int) -> bool:
        with closing(get_connection()) as connection, connection:
            cursor = connection.execute(
                "DELETE FROM exercises WHERE id = ?",
                (exercise_id,),
            )
            return cursor.rowcount > 0


class WorkoutRepository:
    """Репозиторий тренировок."""

    def create(self, workout: Workout) -> int:
        with closing(get_connection()) as connection, connection:
            cursor = connection.execute(
                """
                    INSERT INTO workouts (title, date, notes)
                    VALUES (?, ?, ?)
                    """,
                (
                    workout.title,
                    workout.date,
                    workout.notes,
                ),
            )
            return cursor.lastrowid

    def get_by_id(self, workout_id: int) -> Workout | None:
        with closing(get_connection()) as connection:
            row = connection.execute(
                "SELECT * FROM workouts WHERE id = ?",
                (workout_id,),
            ).fetchone()
            return Workout(**dict(row)) if row else None

    def get_all(self) -> list[Workout]:
        with closing(get_connection()) as connection:
            rows = connection.execute(
                "SELECT * FROM workouts ORDER BY date DESC, id DESC"
            ).fetchall()
            return [Workout(**dict(row)) for row in rows]

    def update(self, workout: Workout) -> bool:
        with closing(get_connection()) as connection, connection:
            cursor = connection.execute(
                """
                    UPDATE workouts
                    SET title = ?, date = ?, notes = ?
                    WHERE id = ?
                    """,
                (
                    workout.title,
                    workout.date,
                    workout.notes,
                    workout.id,
                ),
            )
            return cursor.rowcount > 0

    def delete(self, workout_id: int) -> bool:
        with closing(get_connection()) as connection, connection:
            cursor = connection.execute(
                "DELETE FROM workouts WHERE id = ?",
                (workout_id,),
            )
            return cursor.rowcount > 0


class WorkoutExerciseRepository:
    """Репозиторий упражнений внутри тренировок."""

    def create(self, item: WorkoutExercise) -> int:
        with closing(get_connection()) as connection, connection:
            cursor = connection.execute(
                """
                    INSERT INTO workout_exercises (
                        workout_id,
                        exercise_id,
                        sets,
                        reps,
                        duration,
                        weight
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                (
                    item.workout_id,
                    item.exercise_id,
                    item.sets,
                    item.reps,
                    item.duration,
                    item.weight,
                ),
            )
            return cursor.lastrowid

    def get_by_id(self, item_id: int) -> WorkoutExercise | None:
        with closing(get_connection()) as connection:
            row = connection.execute(
                "SELECT * FROM workout_exercises WHERE id = ?",
                (item_id,),
            ).fetchone()

            return WorkoutExercise(**dict(row)) if row else None

    def get_by_workout(self, workout_id: int) -> list[WorkoutExercise]:
        with closing(get_connection()) as connection:
            rows = connection.execute(
                """
                SELECT * FROM workout_exercises
                WHERE workout_id = ?
                ORDER BY id
                """,
                (workout_id,),
            ).fetchall()

            return [WorkoutExercise(**dict(row)) for row in rows]

    def update(self, item: WorkoutExercise) -> bool:
        with closing(get_connection()) as connection, connection:
            cursor = connection.execute(
                """
                    UPDATE workout_exercises
                    SET exercise_id = ?,
                        sets = ?,
                        reps = ?,
                        duration = ?,
                        weight = ?
                    WHERE id = ?
                    """,
                (
                    item.exercise_id,
                    item.sets,
                    item.reps,
                    item.duration,
                    item.weight,
                    item.id,
                ),
            )
            return cursor.rowcount > 0

    def delete(self, item_id: int) -> bool:
        with closing(get_connection()) as connection, connection:
            cursor = connection.execute(
                "DELETE FROM workout_exercises WHERE id = ?",
                (item_id,),
            )
            return cursor.rowcount > 0

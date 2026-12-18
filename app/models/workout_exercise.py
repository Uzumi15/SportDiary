from dataclasses import dataclass


@dataclass
class WorkoutExercise:
    workout_id: int
    exercise_id: int
    sets: int | None = None
    reps: int | None = None
    duration: int | None = None
    weight: float | None = None
    id: int | None = None

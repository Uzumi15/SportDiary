from dataclasses import dataclass


@dataclass
class Workout:
    title: str
    date: str
    notes: str = ""
    id: int | None = None

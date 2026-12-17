from dataclasses import dataclass


@dataclass
class Exercise:
    name: str
    category: str
    description: str = ""
    id: int | None = None

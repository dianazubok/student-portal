"""Оцінки студентів і шкала ECTS."""

from dataclasses import dataclass, field
from datetime import date

from student_portal.exceptions import InvalidGradeError

MIN_SCORE = 0
MAX_SCORE = 100
ECTS_LETTERS = ("A", "B", "C", "D", "E", "Fx")


def ects_grade(score: int) -> str:
    """Перетворити числову оцінку на літеру ECTS."""
    if not MIN_SCORE <= score <= MAX_SCORE:
        raise InvalidGradeError(f"Оцінка має бути в межах {MIN_SCORE}–{MAX_SCORE}.")

    match score:
        case value if value >= 90:
            return "A"
        case value if value >= 82:
            return "B"
        case value if value >= 75:
            return "C"
        case value if value >= 67:
            return "D"
        case value if value >= 60:
            return "E"
        case _:
            return "Fx"


@dataclass(frozen=True, slots=True)
class Grade:
    """Оцінка студента з певної дисципліни."""

    course: str
    score: int
    graded_on: date = field(default_factory=date.today)

    def __post_init__(self) -> None:
        """Перевірити допустимий діапазон оцінки."""
        if not MIN_SCORE <= self.score <= MAX_SCORE:
            raise InvalidGradeError(f"Оцінка має бути в межах {MIN_SCORE}–{MAX_SCORE}.")

    @property
    def ects(self) -> str:
        """Повернути літерну оцінку ECTS."""
        return ects_grade(self.score)

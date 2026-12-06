"""Класи людей у системі управління студентами."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from statistics import fmean

from student_portal.grades import Grade


@dataclass
class Person(ABC):
    """Абстрактний базовий клас людини."""

    id: int
    first_name: str
    last_name: str

    @property
    def full_name(self) -> str:
        """Повернути повне ім'я людини."""
        return f"{self.first_name} {self.last_name}"

    @property
    @abstractmethod
    def role(self) -> str:
        """Повернути роль людини в системі."""

    def __str__(self) -> str:
        """Повернути текстове представлення людини."""
        return f"{self.last_name} {self.first_name} ({self.role})"


@dataclass
class Student(Person):
    """Студент із переліком отриманих оцінок."""

    grades: list[Grade] = field(default_factory=list)

    @property
    def role(self) -> str:
        """Повернути роль студента."""
        return "студент"

    def add_grade(self, grade: Grade) -> None:
        """Додати оцінку студенту."""
        self.grades.append(grade)

    def grades_for(self, course: str) -> list[Grade]:
        """Отримати оцінки студента з певної дисципліни."""
        return [grade for grade in self.grades if grade.course == course]

    @property
    def average(self) -> float | None:
        """Обчислити середній бал студента."""
        if not self.grades:
            return None
        return fmean(grade.score for grade in self.grades)


@dataclass
class Teacher(Person):
    """Викладач із переліком дисциплін."""

    courses: list[str] = field(default_factory=list)

    @property
    def role(self) -> str:
        """Повернути роль викладача."""
        return "викладач"

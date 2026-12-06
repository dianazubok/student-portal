"""Модель академічної групи студентів."""

from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass, field
from statistics import fmean

from student_portal.exceptions import (
    DuplicateStudentError,
    StudentNotFoundError,
)
from student_portal.grades import ECTS_LETTERS
from student_portal.people import Student


@dataclass
class Group:
    """Академічна група студентів."""

    name: str
    students: dict[int, Student] = field(default_factory=dict)

    def __len__(self) -> int:
        """Повернути кількість студентів у групі."""
        return len(self.students)

    def __iter__(self) -> Iterator[Student]:
        """Забезпечити перебір студентів групи."""
        return iter(self.students.values())

    def add(self, student: Student) -> None:
        """Додати студента до групи."""
        if student.id in self.students:
            raise DuplicateStudentError(f"Студент з ID {student.id} уже є в групі.")
        self.students[student.id] = student

    def get(self, student_id: int) -> Student:
        """Знайти студента за ідентифікатором."""
        try:
            return self.students[student_id]
        except KeyError as error:
            raise StudentNotFoundError(
                f"Студента з ID {student_id} немає в групі."
            ) from error

    def remove(self, student_id: int) -> Student:
        """Видалити студента з групи."""
        student = self.get(student_id)
        del self.students[student_id]
        return student

    @property
    def next_id(self) -> int:
        """Повернути наступний доступний ідентифікатор."""
        return max(self.students, default=0) + 1

    def find(self, query: str) -> list[Student]:
        """Знайти студентів за фрагментом прізвища."""
        normalized_query = query.casefold()
        return [
            student
            for student in self
            if normalized_query in student.last_name.casefold()
        ]

    @property
    def ranking(self) -> list[Student]:
        """Повернути студентів, відсортованих за середнім балом."""
        return sorted(
            self,
            key=lambda student: (
                student.average is None,
                -(student.average or 0),
                student.last_name,
            ),
        )

    @property
    def average(self) -> float | None:
        """Обчислити середній бал групи."""
        averages = [student.average for student in self if student.average is not None]
        return fmean(averages) if averages else None

    @property
    def courses(self) -> set[str]:
        """Повернути перелік усіх дисциплін групи."""
        return {grade.course for student in self for grade in student.grades}

    @property
    def ects_distribution(self) -> dict[str, int]:
        """Повернути розподіл оцінок за шкалою ECTS."""
        counts = Counter(grade.ects for student in self for grade in student.grades)
        return {letter: counts[letter] for letter in ECTS_LETTERS if counts[letter] > 0}

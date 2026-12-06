"""Збереження та завантаження даних групи у форматі JSON."""

import json
from datetime import date
from pathlib import Path
from typing import Any

from student_portal.exceptions import (
    DuplicateStudentError,
    InvalidGradeError,
    StorageError,
)
from student_portal.grades import Grade
from student_portal.group import Group
from student_portal.people import Student


def group_to_dict(group: Group) -> dict[str, Any]:
    """Перетворити академічну групу на словник."""
    return {
        "name": group.name,
        "students": [
            {
                "id": student.id,
                "first_name": student.first_name,
                "last_name": student.last_name,
                "grades": [
                    {
                        "course": grade.course,
                        "score": grade.score,
                        "graded_on": grade.graded_on.isoformat(),
                    }
                    for grade in student.grades
                ],
            }
            for student in group
        ],
    }


def group_from_dict(data: dict[str, Any]) -> Group:
    """Створити академічну групу зі словника."""
    group = Group(name=data["name"])

    for item in data["students"]:
        student = Student(
            id=item["id"],
            first_name=item["first_name"],
            last_name=item["last_name"],
        )

        for grade_data in item.get("grades", []):
            student.add_grade(
                Grade(
                    course=grade_data["course"],
                    score=grade_data["score"],
                    graded_on=date.fromisoformat(grade_data["graded_on"]),
                )
            )

        group.add(student)

    return group


def load_group(path: Path) -> Group:
    """Завантажити академічну групу з JSON-файлу."""
    try:
        with path.open(encoding="utf-8") as file:
            data = json.load(file)
        return group_from_dict(data)
    except FileNotFoundError as error:
        raise StorageError(f"файл даних не знайдено: {path}") from error
    except (
        json.JSONDecodeError,
        KeyError,
        TypeError,
        ValueError,
        InvalidGradeError,
        DuplicateStudentError,
    ) as error:
        raise StorageError(f"файл {path} має неправильний формат: {error}") from error


def save_group(group: Group, path: Path) -> None:
    """Зберегти академічну групу у JSON-файл."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as file:
            json.dump(
                group_to_dict(group),
                file,
                ensure_ascii=False,
                indent=2,
            )
    except OSError as error:
        raise StorageError(f"не вдалося зберегти файл {path}: {error}") from error

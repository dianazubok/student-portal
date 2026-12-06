"""Консольний інтерфейс системи управління студентами."""

from dataclasses import replace
from pathlib import Path

from student_portal.exceptions import PortalError
from student_portal.grades import Grade
from student_portal.group import Group
from student_portal.people import Student
from student_portal.storage import load_group, save_group

DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "group.json"


def format_average(average: float | None) -> str:
    """Форматувати середній бал."""
    return f"{average:.2f}" if average is not None else "немає оцінок"


def print_students(students: list[Student]) -> None:
    """Вивести список студентів."""
    if not students:
        print("Студентів не знайдено.")
        return

    for student in students:
        print(
            f"{student.id}. {student.last_name} {student.first_name} — "
            f"середній бал: {format_average(student.average)}"
        )


def print_menu() -> None:
    """Вивести головне меню."""
    print("\n=== СИСТЕМА УПРАВЛІННЯ СТУДЕНТАМИ ===")
    print("1. Переглянути список студентів")
    print("2. Рейтинг студентів")
    print("3. Пошук студентів за прізвищем")
    print("4. Додати студента")
    print("5. Додати оцінку")
    print("6. Видалити студента")
    print("7. Розподіл оцінок ECTS")
    print("8. Виправити останню оцінку студента")
    print("0. Зберегти дані та вийти")


def add_student(group: Group) -> None:
    """Додати нового студента."""
    first_name = input("Введіть ім'я: ").strip()
    last_name = input("Введіть прізвище: ").strip()

    if not first_name or not last_name:
        print("Ім'я та прізвище не можуть бути порожніми.")
        return

    student = Student(
        id=group.next_id,
        first_name=first_name,
        last_name=last_name,
    )
    group.add(student)
    print(f"Додано: {student}")


def add_grade(group: Group) -> None:
    """Додати оцінку студенту."""
    try:
        student_id = int(input("Введіть ID студента: "))
        student = group.get(student_id)
        course = input("Введіть назву дисципліни: ").strip()

        if not course:
            print("Назва дисципліни не може бути порожньою.")
            return

        score = int(input("Введіть оцінку (0–100): "))
        grade = Grade(course=course, score=score)
        student.add_grade(grade)

        print(f"{student.last_name} {student.first_name}: {grade.score} ({grade.ects})")
    except ValueError:
        print("Помилка: потрібно ввести ціле число.")
    except PortalError as error:
        print(f"Помилка: {error}")


def delete_student(group: Group) -> None:
    """Видалити студента за ID."""
    try:
        student_id = int(input("Введіть ID студента: "))
        student = group.remove(student_id)
        print(f"Видалено: {student}")
    except ValueError:
        print("Помилка: потрібно ввести ціле число.")
    except PortalError as error:
        print(f"Помилка: {error}")


def correct_last_grade(group: Group) -> None:
    """Виправити останню оцінку студента з певної дисципліни."""
    try:
        student_id = int(input("Введіть ID студента: "))
        student = group.get(student_id)
        course = input("Введіть назву дисципліни: ").strip()

        if not course:
            print("Назва дисципліни не може бути порожньою.")
            return

        matching_indices = [
            index
            for index, grade in enumerate(student.grades)
            if grade.course.casefold() == course.casefold()
        ]

        if not matching_indices:
            print("Оцінок з цієї дисципліни не знайдено.")
            return

        index = matching_indices[-1]
        old_grade = student.grades[index]

        new_score = int(input("Введіть нову оцінку (0–100): "))
        student.grades[index] = replace(old_grade, score=new_score)

        print(
            f"Оцінку виправлено: {student.last_name} {student.first_name}, "
            f"{course}: {old_grade.score} → {new_score} "
            f"({student.grades[index].ects})"
        )
    except ValueError:
        print("Помилка: потрібно ввести ціле число.")
    except PortalError as error:
        print(f"Помилка: {error}")


def run(group: Group) -> None:
    """Запустити головне меню програми."""
    while True:
        print_menu()
        choice = input("Оберіть пункт меню: ").strip()

        match choice:
            case "1":
                print_students(list(group))
            case "2":
                print("\nРейтинг студентів:")
                print_students(group.ranking)
            case "3":
                query = input("Введіть фрагмент прізвища: ").strip()
                print_students(group.find(query))
            case "4":
                add_student(group)
            case "5":
                add_grade(group)
            case "6":
                delete_student(group)
            case "7":
                print("\nРозподіл оцінок ECTS:")
                distribution = group.ects_distribution
                if distribution:
                    for letter, count in distribution.items():
                        print(f"{letter}: {'█' * count} ({count})")
                else:
                    print("Оцінок поки немає.")
            case "8":
                correct_last_grade(group)
            case "0":
                print("Дані збережено. До побачення!")
                break
            case _:
                print("Невірний пункт меню. Спробуйте ще раз.")


def main() -> None:
    """Завантажити групу, запустити меню та зберегти зміни."""
    try:
        group = load_group(DATA_FILE)
        run(group)
        save_group(group, DATA_FILE)
    except PortalError as error:
        print(f"Помилка роботи із системою: {error}")


if __name__ == "__main__":
    main()

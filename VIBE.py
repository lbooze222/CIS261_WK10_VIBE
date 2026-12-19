"""Manage student records, test scores, and calculated grades."""

# Laura Booze
# CIS261
# VIBE Coding

from dataclasses import dataclass, field


@dataclass
class Student:
    student_id: str
    name: str
    scores: list[float] = field(default_factory=list)


def calculate_average(scores: list[float]) -> float | None:
    """Return the average score, or None when no scores have been recorded."""
    if not scores:
        return None
    return sum(scores) / len(scores)


def calculate_letter_grade(average: float) -> str:
    """Convert a percentage average to a letter grade."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def add_student(students: dict[str, Student]) -> None:
    student_id = input("Student ID: ").strip()
    if not student_id:
        print("Student ID cannot be blank.")
        return
    if student_id in students:
        print("That student ID already exists.")
        return

    name = input("Student name: ").strip()
    if not name:
        print("Student name cannot be blank.")
        return

    students[student_id] = Student(student_id=student_id, name=name)
    print(f"Added {name}.")


def record_score(students: dict[str, Student]) -> None:
    student_id = input("Student ID: ").strip()
    student = students.get(student_id)
    if student is None:
        print("Student not found.")
        return

    try:
        score = float(input("Test score (0-100): "))
    except ValueError:
        print("Enter a numeric score.")
        return

    if not 0 <= score <= 100:
        print("Score must be between 0 and 100.")
        return

    student.scores.append(score)
    print(f"Recorded {score:g} for {student.name}.")


def display_records(students: dict[str, Student]) -> None:
    if not students:
        print("No student records found.")
        return

    print("\nStudent Records")
    print("-" * 60)
    for student in students.values():
        scores = ", ".join(f"{score:g}" for score in student.scores) or "None"
        average = calculate_average(student.scores)
        if average is None:
            grade = "N/A"
            average_text = "N/A"
        else:
            grade = calculate_letter_grade(average)
            average_text = f"{average:.2f}"
        print(
            f"ID: {student.student_id} | Name: {student.name} | "
            f"Scores: {scores} | Average: {average_text} | Grade: {grade}"
        )


def remove_student(students: dict[str, Student]) -> None:
    student_id = input("Student ID to remove: ").strip()
    student = students.pop(student_id, None)
    if student is None:
        print("Student not found.")
    else:
        print(f"Removed {student.name}.")


def main() -> None:
    students: dict[str, Student] = {}
    actions = {
        "1": ("Add student", lambda: add_student(students)),
        "2": ("Record test score", lambda: record_score(students)),
        "3": ("View student records", lambda: display_records(students)),
        "4": ("Remove student", lambda: remove_student(students)),
    }

    while True:
        print("\nStudent Record Manager")
        for choice, (label, _) in actions.items():
            print(f"{choice}. {label}")
        print("5. Exit")

        choice = input("Choose an option: ").strip()
        if choice == "5":
            print("Goodbye.")
            break
        action = actions.get(choice)
        if action is None:
            print("Invalid option. Choose 1-5.")
            continue
        action[1]()


if __name__ == "__main__":
    main()

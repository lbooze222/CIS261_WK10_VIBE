"""Manage student records, test scores, and calculated grades."""

# Laura Booze
# CIS261
# VIBE Coding - Student Grade Calculator

import csv
import os
from pathlib import Path
import sys
from dataclasses import dataclass, field

TEST_COUNT = 3
RECORDS_FILE = Path("student_grades.txt")
RECORD_HEADERS = ("name", "id", "test1", "test2", "test3", "average", "grade")


@dataclass
class Student:
    student_id: str
    name: str
    test_scores: list[float] = field(default_factory=list)

    @property
    def id(self) -> str:
        return self.student_id

    @property
    def average(self) -> float | None:
        return calculate_average(self.test_scores)

    @property
    def grade(self) -> str:
        average = self.average
        return calculate_letter_grade(average) if average is not None else "N/A"


def calculate_average(scores: list[float]) -> float | None:
    """Return the average of three scores, or None until all are recorded."""
    if len(scores) != TEST_COUNT:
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

    if len(student.test_scores) >= TEST_COUNT:
        print(f"All {TEST_COUNT} test scores have already been recorded.")
        return

    scores: list[float] = []
    for test_number in range(1, TEST_COUNT + 1):
        try:
            score = float(input(f"Test{test_number} score (0-100): "))
        except ValueError:
            print("Enter a numeric score.")
            return

        if not 0 <= score <= 100:
            print("Score must be between 0 and 100.")
            return
        scores.append(score)

    student.test_scores.extend(scores)
    print(f"Recorded all {TEST_COUNT} test scores for {student.name}.")


def _print_student_table(students: list[Student]) -> None:
    headers = ("ID", "Name", "Test1", "Test2", "Test3", "Average", "Grade")
    rows: list[list[str]] = []
    for student in students:
        scores = [
            f"{score:.2f}" if index < len(student.test_scores) else "N/A"
            for index, score in enumerate(student.test_scores[:TEST_COUNT])
        ]
        scores.extend(["N/A"] * (TEST_COUNT - len(scores)))
        average = student.average
        average_text = f"{average:.2f}" if average is not None else "N/A"
        rows.append(
            [student.id, student.name, *scores, average_text, student.grade]
        )

    widths = [
        max(len(header), *(len(row[index]) for row in rows))
        for index, header in enumerate(headers)
    ]
    border = "+" + "+".join("-" * (width + 2) for width in widths) + "+"

    def format_row(values: tuple[str, ...] | list[str]) -> str:
        return "| " + " | ".join(
            value.ljust(widths[index]) for index, value in enumerate(values)
        ) + " |"

    print(border)
    print(format_row(headers))
    print(border)
    for row in rows:
        print(format_row(row))
    print(border)


def display_records(students: dict[str, Student]) -> None:
    if not students:
        print("No student records found.")
        return

    print("\nStudent Records")
    _print_student_table(list(students.values()))

    averages: list[tuple[Student, float]] = []
    for student in students.values():
        average = student.average
        if average is not None:
            averages.append((student, average))

    if not averages:
        print("Class statistics are unavailable until a student has three scores.")
        return

    highest = max(averages, key=lambda item: item[1])
    lowest = min(averages, key=lambda item: item[1])
    class_average = sum(average for _, average in averages) / len(averages)
    print("\nClass Statistics")
    print(
        f"Highest average: {highest[0].name} ({highest[0].student_id}) "
        f"- {highest[1]:.2f}"
    )
    print(
        f"Lowest average: {lowest[0].name} ({lowest[0].student_id}) "
        f"- {lowest[1]:.2f}"
    )
    print(f"Class average: {class_average:.2f}")


def search_student(students: dict[str, Student]) -> None:
    query = input("Student name to search: ").strip().casefold()
    if not query:
        print("Enter a name to search.")
        return

    matches = [
        student for student in students.values()
        if query in student.name.casefold()
    ]
    if not matches:
        print("No matching students found.")
        return

    _print_student_table(matches)


def save_records(
    students: dict[str, Student], file_path: Path = RECORDS_FILE
) -> None:
    with file_path.open("w", encoding="utf-8") as file:
        writer = csv.writer(file, delimiter="|")
        writer.writerow(RECORD_HEADERS)
        for student in students.values():
            average = student.average
            scores = (
                [f"{score:g}" for score in student.test_scores]
                if student.test_scores
                else [""] * TEST_COUNT
            )
            writer.writerow(
                [
                    student.name,
                    student.id,
                    *scores,
                    f"{average:.2f}" if average is not None else "",
                    student.grade if average is not None else "",
                ]
            )


def load_records(file_path: Path = RECORDS_FILE) -> dict[str, Student]:
    try:
        with file_path.open(encoding="utf-8") as file:
            reader = csv.reader(file, delimiter="|")
            headers = next(reader, None)
            if headers is None:
                return {}
            if tuple(headers) != RECORD_HEADERS:
                raise ValueError("the file has an invalid pipe-delimited header")

            records = []
            for line_number, row in enumerate(reader, start=2):
                if len(row) != len(RECORD_HEADERS):
                    raise ValueError(
                        f"line {line_number} must contain seven fields"
                    )

                name, student_id, *fields = row
                score_fields = fields[:TEST_COUNT]
                if not any(score_fields):
                    if fields[TEST_COUNT] or fields[TEST_COUNT + 1]:
                        raise ValueError(
                            f"line {line_number} cannot have an average or grade "
                            "without test scores"
                        )
                    scores = []
                else:
                    if any(not value for value in score_fields):
                        raise ValueError(
                            f"line {line_number} must contain all three test scores"
                        )
                    try:
                        scores = [float(value) for value in score_fields]
                        stored_average = float(fields[TEST_COUNT])
                    except ValueError as error:
                        raise ValueError(
                            f"line {line_number} contains a non-numeric score "
                            "or average"
                        ) from error
                    average = calculate_average(scores)
                    if (
                        average is None
                        or f"{stored_average:.2f}" != f"{average:.2f}"
                    ):
                        raise ValueError(
                            f"line {line_number} has an incorrect average"
                        )
                    if fields[TEST_COUNT + 1] != calculate_letter_grade(average):
                        raise ValueError(f"line {line_number} has an incorrect grade")

                records.append(
                    {
                        "student_id": student_id,
                        "name": name,
                        "scores": scores,
                    }
                )
    except FileNotFoundError:
        return {}

    students: dict[str, Student] = {}
    for index, record in enumerate(records, start=1):
        if not isinstance(record, dict):
            raise ValueError(f"record {index} must be an object")

        student_id = record.get("student_id")
        name = record.get("name")
        scores = record.get("scores")
        if not isinstance(student_id, str) or not student_id.strip():
            raise ValueError(f"record {index} has an invalid student ID")
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"record {index} has an invalid student name")
        if not isinstance(scores, list) or len(scores) not in (0, TEST_COUNT):
            raise ValueError(f"record {index} must have zero or three test scores")
        if any(
            isinstance(score, bool)
            or not isinstance(score, (int, float))
            or not 0 <= score <= 100
            for score in scores
        ):
            raise ValueError(f"record {index} contains an invalid test score")
        if student_id in students:
            raise ValueError(f"duplicate student ID in record {index}: {student_id}")

        students[student_id] = Student(
            student_id=student_id,
            name=name,
            test_scores=[float(score) for score in scores],
        )
    return students


def read_menu_choice() -> str:
    prompt = "Choose an option (or press ESC to exit): "
    if not sys.stdin.isatty():
        return input(prompt).strip()

    print(prompt, end="", flush=True)
    if os.name == "nt":
        import msvcrt

        choice = msvcrt.getwch()
    else:
        import termios
        import tty

        file_descriptor = sys.stdin.fileno()
        previous_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setraw(file_descriptor)
            choice = os.read(file_descriptor, 1).decode("utf-8")
        finally:
            termios.tcsetattr(file_descriptor, termios.TCSADRAIN, previous_settings)

    print("ESC" if choice == "\x1b" else choice)
    return choice


def remove_student(students: dict[str, Student]) -> None:
    student_id = input("Student ID to remove: ").strip()
    student = students.pop(student_id, None)
    if student is None:
        print("Student not found.")
    else:
        print(f"Removed {student.name}.")


def main() -> None:
    try:
        students = load_records()
    except (OSError, ValueError) as error:
        print(f"Could not load {RECORDS_FILE}: {error}")
        return

    actions = {
        "1": ("Add student", lambda: add_student(students)),
        "2": ("Record test score", lambda: record_score(students)),
        "3": ("View student records", lambda: display_records(students)),
        "4": ("Remove student", lambda: remove_student(students)),
        "5": ("Search for a student", lambda: search_student(students)),
    }

    while True:
        print("\nStudent Record Manager")
        for choice, (label, _) in actions.items():
            print(f"{choice}. {label}")

        choice = read_menu_choice()
        if choice in ("\x1b", "ESC"):
            try:
                save_records(students)
            except OSError as error:
                print(f"Could not save {RECORDS_FILE}: {error}")
                continue
            print("Goodbye.")
            break
        action = actions.get(choice)
        if action is None:
            print("Invalid option. Choose 1-5 or press ESC.")
            continue
        action[1]()
        if choice in {"1", "2", "4"}:
            try:
                save_records(students)
            except OSError as error:
                print(f"Could not save {RECORDS_FILE}: {error}")


if __name__ == "__main__":
    main()

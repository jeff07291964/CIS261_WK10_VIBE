#!/usr/bin/env python3
# Jeffery Woodruff
# CIS261
# WK10 VIBE Coding

import os
import sys
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

DATA_FILE = "student_grades.txt"
FIELD_SEPARATOR = "|"
print("=" *60)
print("Welcome to the student grade management system!")
print("=" * 60)



print("=" * 60)
print("Student Grade Calculator")
print("=" *60)
@dataclass
class Student:
    name: str
    student_id: str
    test1: float
    test2: float
    test3: float
    average: float = field(init=False)
    grade: str = field(init=False)

    def __post_init__(self):
        self.recalculate()

    def recalculate(self) -> None:
        self.average = round((self.test1 + self.test2 + self.test3) / 3.0, 2)
        self.grade = calculate_grade(self.average)

    def to_record(self) -> str:
        return FIELD_SEPARATOR.join(
            [
                self.name,
                self.student_id,
                f"{self.test1:.2f}",
                f"{self.test2:.2f}",
                f"{self.test3:.2f}",
                f"{self.average:.2f}",
                self.grade,
            ]
        )

    @staticmethod
    def from_record(record: str) -> Optional["Student"]:
        parts = record.strip().split(FIELD_SEPARATOR)
        if len(parts) != 7:
            return None
        try:
            name = parts[0].strip()
            student_id = parts[1].strip()
            test1 = float(parts[2])
            test2 = float(parts[3])
            test3 = float(parts[4])
        except ValueError:
            return None

        if not name or not student_id:
            return None

        student = Student(name=name, student_id=student_id, test1=test1, test2=test2, test3=test3)
        return student


def calculate_grade(average: float) -> str:
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def load_students(filename: str = DATA_FILE) -> List[Student]:
    students: List[Student] = []
    if not os.path.exists(filename):
        return students

    try:
        with open(filename, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                line = line.strip()
                if not line:
                    continue
                student = Student.from_record(line)
                if student is None:
                    print(f"Skipping invalid record on line {line_number}: {line}")
                    continue
                students.append(student)
    except OSError as error:
        print(f"Error reading {filename}: {error}")
    return students


def save_students(students: List[Student], filename: str = DATA_FILE) -> bool:
    try:
        with open(filename, "w", encoding="utf-8") as file:
            for student in students:
                file.write(student.to_record() + "\n")
        return True
    except OSError as error:
        print(f"Error writing to {filename}: {error}")
        return False


def prompt_scores() -> Optional[Tuple[float, float, float]]:
    raw = input("Enter three test scores separated by spaces or commas: ").strip()
    if not raw:
        print("No scores entered.")
        return None

    tokens = [token.strip() for token in raw.replace(",", " ").split() if token.strip()]
    if len(tokens) != 3:
        print("Please enter exactly three scores.")
        return None

    scores: List[float] = []
    for token in tokens:
        try:
            value = float(token)
        except ValueError:
            print(f"Invalid score '{token}'. Scores must be numbers.")
            return None
        if value < 0 or value > 100:
            print(f"Score {value} is out of range. Must be 0-100.")
            return None
        scores.append(value)

    return scores[0], scores[1], scores[2]


def prompt_score_updates(student: Student) -> Optional[Tuple[float, float, float]]:
    print("Enter new scores, or press Enter to keep the current score.")
    values = []
    for label, current in [("Test 1", student.test1), ("Test 2", student.test2), ("Test 3", student.test3)]:
        raw = input(f"{label} [{current:.2f}]: ").strip()
        if raw == "":
            values.append(current)
            continue
        try:
            value = float(raw)
        except ValueError:
            print(f"Invalid score '{raw}'. Scores must be numbers.")
            return None
        if value < 0 or value > 100:
            print(f"Score {value} is out of range. Must be 0-100.")
            return None
        values.append(value)

    return values[0], values[1], values[2]


def find_student(students: List[Student], name: str) -> Optional[Student]:
    needle = name.strip().lower()
    if not needle:
        return None
    for student in students:
        if student.name.lower() == needle:
            return student
    return None


def display_students(students: List[Student]) -> None:
    if not students:
        print("No students available.")
        return

    header = (
        f"{'Name':<15} | {'ID':<10} | {'Test 1':>7} | {'Test 2':>7} | {'Test 3':>7} | {'Avg':>7} | {'Grade':>5}"
    )
    print(header)
    print("-" * len(header))
    for student in students:
        print(
            f"{student.name:<15} | {student.student_id:<10} | {student.test1:7.2f} | {student.test2:7.2f} | {student.test3:7.2f} | {student.average:7.2f} | {student.grade:>5}"
        )


def class_statistics(students: List[Student]) -> None:
    if not students:
        print("No students available.")
        return

    averages = [student.average for student in students]
    highest = max(students, key=lambda s: s.average)
    lowest = min(students, key=lambda s: s.average)
    class_avg = round(sum(averages) / len(averages), 2)

    grade_counts = {"A": 0, "B": 0, "C": 0, "D": 0, "F": 0}
    for student in students:
        if student.grade in grade_counts:
            grade_counts[student.grade] += 1
        else:
            grade_counts["F"] += 1

    print(f"Class average: {class_avg:.2f}")
    print(f"Highest average: {highest.name} ({highest.average:.2f})")
    print(f"Lowest average: {lowest.name} ({lowest.average:.2f})")
    print("Grade distribution:")
    print(f"  A: {grade_counts['A']}  B: {grade_counts['B']}  C: {grade_counts['C']}  D: {grade_counts['D']}  F: {grade_counts['F']}")


def add_student(students: List[Student]) -> None:
    name = input("Student name: ").strip()
    if not name:
        print("Student name cannot be empty.")
        return

    student_id = input("Student ID: ").strip()
    if not student_id:
        print("Student ID cannot be empty.")
        return

    if find_student(students, name) is not None:
        print("A student with that name already exists.")
        return

    if any(student.student_id == student_id for student in students):
        print("A student with that ID already exists.")
        return

    scores = prompt_scores()
    if scores is None:
        return

    test1, test2, test3 = scores
    student = Student(name=name, student_id=student_id, test1=test1, test2=test2, test3=test3)
    students.append(student)
    print(f"Added {student.name}.")


def add_scores_to_student(students: List[Student]) -> None:
    name = input("Student name: ").strip()
    student = find_student(students, name)
    if student is None:
        print("Student not found.")
        return

    print("Current scores:", f"{student.test1:.2f}, {student.test2:.2f}, {student.test3:.2f}")
    scores = prompt_score_updates(student)
    if scores is None:
        return

    student.test1, student.test2, student.test3 = scores
    student.recalculate()
    print(f"Updated scores for {student.name}.")


def search_student(students: List[Student]) -> None:
    name = input("Search name: ").strip()
    student = find_student(students, name)
    if student is None:
        print("Student not found.")
        return

    print("Found student:")
    print(
        f"Name: {student.name}\nID: {student.student_id}\nTest 1: {student.test1:.2f}\nTest 2: {student.test2:.2f}\nTest 3: {student.test3:.2f}\nAverage: {student.average:.2f}\nGrade: {student.grade}"
    )


def save_records_to_text(students: List[Student]) -> None:
    if save_students(students):
        print(f"All student records saved to {DATA_FILE}.")


def main() -> None:
    students = load_students()
    print(f"Loaded {len(students)} students from {DATA_FILE}.")

    while True:
        print("\nStudent Records - Menu")
        print("1) List students")
        print("2) Add new student record")
        print("3) Add or update test scores for student")
        print("4) Class statistics")
        print("5) Search student by name")
        print("6) Save all student records")
        print("0) Exit without saving")
        print("(Type ESC or esc to exit)")
        choice = input("Choose an option: ").strip()
        if choice == "\x1b" or choice.lower() == "esc":
            print("Exiting without saving.")
            break
        if choice == "1":
            display_students(students)
        elif choice == "2":
            add_student(students)
        elif choice == "3":
            add_scores_to_student(students)
        elif choice == "4":
            class_statistics(students)
        elif choice == "5":
            search_student(students)
        elif choice == "6":
            save_records_to_text(students)
        elif choice == "0":
            print("Exiting without saving.")
            break
        else:
            print("Unknown option. Please choose a valid menu number.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting without saving.")

#Jeff Woodruff
#CIS261
#WK10 VIBE Coding

#!/usr/bin/env python3
"""
VIBE - Student records manager

Features:
- Add / remove students
- Record test scores
- Compute averages and letter grades
- Persist data to `students.json`

Usage: run `python VIBE.py` for interactive menu or `python VIBE.py --demo` to run a short demo.
"""

import json
import sys
from typing import Dict, List

STUDENTS_FILE = "students.json"


def load_students() -> Dict[str, Dict]:
    try:
        with open(STUDENTS_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)
            if not isinstance(raw, dict):
                print("Warning: students.json malformed, starting fresh.")
                return {}

            clean = {}
            for k, v in raw.items():
                if not isinstance(v, dict):
                    print(f"Skipping invalid record for {k}")
                    continue

                name = v.get("name")
                sid = v.get("id")
                scores = v.get("scores", [])
                if not name or not sid or not isinstance(scores, list):
                    print(f"Skipping incomplete record for {k}")
                    continue

                cleaned_scores = []
                for s in scores:
                    try:
                        cleaned_scores.append(float(s))
                    except Exception:
                        pass

                if len(cleaned_scores) != 3:
                    print(f"Skipping {k}: requires exactly 3 valid scores")
                    continue

                clean[k] = {"name": name, "id": str(sid), "scores": cleaned_scores}
            return clean
    except FileNotFoundError:
        return {}


def save_students(data: Dict[str, Dict]):
    with open(STUDENTS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def add_student(data: Dict[str, Dict], name: str, student_id: str, scores: List[float]) -> tuple[bool, str]:
    key = name.strip()
    sid = student_id.strip()
    if not key:
        return False, "Empty student name"
    if not sid:
        return False, "Empty student ID"
    if key in data:
        return False, "Student name already exists"

    for s in data.values():
        if s.get("id") == sid:
            return False, "Student ID already in use"

    if not validate_scores(scores):
        return False, "Scores must be exactly three numbers between 0 and 100"

    data[key] = {"name": key, "id": sid, "scores": [float(s) for s in scores]}
    return True, ""


def remove_student(data: Dict[str, Dict], name: str) -> bool:
    return data.pop(name, None) is not None


def set_scores(data: Dict[str, Dict], name: str, scores: List[float]) -> tuple[bool, str]:
    if name not in data:
        return False, "Student not found"
    if not validate_scores(scores):
        return False, "Scores must be exactly three numbers between 0 and 100"

    data[name]["scores"] = [float(s) for s in scores]
    return True, ""


def validate_scores(scores: List[float]) -> bool:
    if not isinstance(scores, list) or len(scores) != 3:
        return False
    for s in scores:
        try:
            val = float(s)
        except Exception:
            return False
        if val < 0 or val > 100:
            return False
    return True


def average(scores: List[float]) -> float:
    if not scores:
        return 0.0
    return sum(scores) / len(scores)


def letter_grade(avg: float) -> str:
    if avg >= 90:
        return "A"
    if avg >= 80:
        return "B"
    if avg >= 70:
        return "C"
    if avg >= 60:
        return "D"
    return "F"


def list_students(data: Dict[str, Dict]):
    if not data:
        print("No students recorded.")
        return
    for key, s in sorted(data.items()):
        avg = average(s.get("scores", []))
        scores = s.get("scores", [])
        print(
            f"{s['name']} (ID: {s.get('id','')}) - avg={avg:.2f} grade={letter_grade(avg)} tests={scores}"
        )


def view_student(data: Dict[str, Dict], name: str):
    s = data.get(name)
    if not s:
        print("Student not found.")
        return

    scores = s.get("scores", [])
    avg = average(scores)
    print(f"Name: {s['name']}")
    print(f"ID: {s.get('id','')}")
    if len(scores) >= 3:
        print(f"Test1: {scores[0]}  Test2: {scores[1]}  Test3: {scores[2]}")
    else:
        print(f"Scores: {scores}")
    print(f"Average: {avg:.2f}")
    print(f"Letter grade: {letter_grade(avg)}")


def prompt_scores(expected: int = 3) -> List[float]:
    raw = input(f"Enter {expected} scores separated by spaces or commas: ").strip()
    if not raw:
        return []

    parts = [p.strip() for p in raw.replace(",", " ").split()]
    scores: List[float] = []
    for p in parts:
        try:
            val = float(p)
            if val < 0 or val > 100:
                print(f"Score out of range (0-100): {p}")
                continue
            scores.append(val)
        except ValueError:
            print(f"Skipping invalid score: {p}")

    if len(scores) != expected:
        print(f"Expected {expected} valid scores; got {len(scores)}")
    return scores


def demo():
    data: Dict[str, Dict] = {}
    add_student(data, "Alice", "A001", [95, 87, 92])
    add_student(data, "Bob", "B002", [78, 82, 85])
    save_students(data)
    print("Demo data written to students.json")
    list_students(data)


def main():
    data = load_students()
    while True:
        print("\nStudent Records - Menu")
        print("1) List students")
        print("2) Add student")
        print("3) Remove student")
        print("4) Add scores to student")
        print("5) View student")
        print("6) Save and exit")
        print("0) Exit without saving")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            list_students(data)
        elif choice == "2":
            name = input("Student name: ").strip()
            sid = input("Student ID: ").strip()
            print("Enter three test scores:")
            scores = prompt_scores()
            ok, msg = add_student(data, name, sid, scores)
            if ok:
                print("Student added.")
            else:
                print(f"Failed to add: {msg}")
        elif choice == "3":
            name = input("Student name to remove: ").strip()
            if remove_student(data, name):
                print("Removed.")
            else:
                print("Not found.")
        elif choice == "4":
            name = input("Student name: ").strip()
            if name not in data:
                print("Student not found.")
                continue
            print("Enter three test scores to set (will replace existing):")
            scores = prompt_scores()
            ok, msg = set_scores(data, name, scores)
            if ok:
                print("Scores set.")
            else:
                print(f"Failed to set scores: {msg}")
        elif choice == "5":
            name = input("Student name: ").strip()
            view_student(data, name)
        elif choice == "6":
            save_students(data)
            print("Saved. Exiting.")
            break
        elif choice == "0":
            print("Exiting without saving.")
            break
        else:
            print("Unknown option")


if __name__ == "__main__":
    if "--demo" in sys.argv:
        demo()
        sys.exit(0)
    main()


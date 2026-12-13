"""
Command-Line Interface (CLI) entry point for Smart Student Study Planner.
Demonstrates Unit 2: Command-Line Arguments (argparse) and Exception Handling
(try, except, else, finally).

Usage examples:
    python main.py --student_id 1 --name "Rahul Sharma"
    python main.py --student_id 101 --name "Rahul" --marks 44 88 76 --study_hours 3.5
"""
import argparse
import sys
from datetime import datetime

from database.sqlite_db import SQLiteDatabase
from modules.exceptions import (
    DatabaseOperationError,
    InvalidDateError,
    InvalidMarksError,
    MissingStudentDetailsError,
    NegativeStudyHoursError,
)
from modules.performance_analyzer import PerformanceAnalyzer


def validate_cli_inputs(
    student_id: int,
    name: str,
    marks: list[float] | None,
    study_hours: float,
    exam_date: str,
) -> dict:
    """Validate CLI parameters and raise domain-specific exceptions on invalid inputs."""
    if student_id <= 0 or not name or not name.strip():
        raise MissingStudentDetailsError("Valid --student_id (>0) and --name are required.")
    if study_hours < 0:
        raise NegativeStudyHoursError(f"Study hours cannot be negative: {study_hours}")
    try:
        datetime.strptime(exam_date, "%Y-%m-%d")
    except ValueError as exc:
        raise InvalidDateError(f"Invalid date '{exam_date}'. Expected YYYY-MM-DD.") from exc

    cleaned_marks: list[float] = []
    for m in marks or []:
        if m < 0 or m > 100:
            raise InvalidMarksError(f"Marks must be between 0 and 100. Received: {m}")
        cleaned_marks.append(float(m))

    return {
        "student_id": student_id,
        "name": name.strip(),
        "marks": cleaned_marks,
        "study_hours": float(study_hours),
        "exam_date": exam_date,
    }


def run_cli(argv: list[str] | None = None) -> dict:
    """Parse CLI arguments and execute summary with try/except/else/finally."""
    parser = argparse.ArgumentParser(
        description="Smart Student Study Planner & Performance Analyzer CLI (Unit 2)"
    )
    parser.add_argument("--student_id", type=int, required=True, help="Numeric Student ID")
    parser.add_argument("--name", type=str, required=True, help="Student full name")
    parser.add_argument(
        "--marks",
        type=float,
        nargs="*",
        default=[44.0, 88.0, 76.0, 58.0, 64.0],
        help="Optional list of subject marks (0-100)",
    )
    parser.add_argument(
        "--study_hours",
        type=float,
        default=4.0,
        help="Planned daily study hours (>= 0)",
    )
    parser.add_argument(
        "--date",
        type=str,
        default=datetime.today().strftime("%Y-%m-%d"),
        help="Reference date in YYYY-MM-DD format",
    )

    args = parser.parse_args(argv)
    status_report = {"status": "unknown", "logs": []}

    try:
        validated = validate_cli_inputs(
            args.student_id, args.name, args.marks, args.study_hours, args.date
        )
        db = SQLiteDatabase()
        student_row = db.get_student_by_id(validated["student_id"])
    except (
        MissingStudentDetailsError,
        InvalidMarksError,
        NegativeStudyHoursError,
        InvalidDateError,
        DatabaseOperationError,
    ) as err:
        status_report["status"] = "error"
        status_report["error"] = f"{type(err).__name__}: {err}"
        status_report["logs"].append(f"EXCEPT caught {type(err).__name__}: {err}")
    else:
        marks_list = validated["marks"]
        avg = round(sum(marks_list) / len(marks_list), 2) if marks_list else 0.0
        grade = PerformanceAnalyzer.compute_grade(avg) if marks_list else "N/A"
        status_report["status"] = "success"
        status_report["validated"] = validated
        status_report["average_marks"] = avg
        status_report["grade"] = grade
        status_report["db_student_found"] = bool(student_row)
        status_report["logs"].append(
            f"ELSE block executed: Student {validated['name']} (#{validated['student_id']}) "
            f"Avg={avg}%, Grade={grade}."
        )
    finally:
        status_report["logs"].append("FINALLY block executed: CLI cleanup complete.")

    return status_report


if __name__ == "__main__":
    result = run_cli(sys.argv[1:])
    for line in result["logs"]:
        print(line)
    if result["status"] == "error":
        sys.exit(1)

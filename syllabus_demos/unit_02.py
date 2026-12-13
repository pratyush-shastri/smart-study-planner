"""
UNIT 2: Command-Line Arguments and Exception Handling.
Demonstrates argparse CLI parsing (main.py) and try / except / else / finally
handling for InvalidMarksError, NegativeStudyHoursError, MissingStudentDetailsError,
InvalidDateError, and InvalidCSVError.
"""
from main import run_cli
from modules.csv_analysis import load_csv_marks_matrix
from modules.exceptions import InvalidCSVError


def run_demo(custom_input: dict | None = None) -> dict:
    student_id = str((custom_input or {}).get("student_id", "101"))
    name = str((custom_input or {}).get("name", "Rahul Sharma"))

    # 1. Valid argparse invocation
    valid_cli_result = run_cli(
        ["--student_id", student_id, "--name", name, "--marks", "44", "88", "76", "--study_hours", "4.5"]
    )

    # 2. Invalid marks exception demonstration
    invalid_marks_result = run_cli(
        ["--student_id", student_id, "--name", name, "--marks", "125", "-5"]
    )

    # 3. Negative study hours exception demonstration
    negative_hours_result = run_cli(
        ["--student_id", student_id, "--name", name, "--study_hours", "-2.0"]
    )

    # 4. Invalid date exception demonstration
    invalid_date_result = run_cli(
        ["--student_id", student_id, "--name", name, "--date", "13-99-2026"]
    )

    # 5. Invalid CSV exception demonstration
    try:
        load_csv_marks_matrix("data/non_existent_file.csv")
    except InvalidCSVError as exc:
        csv_error_msg = f"Caught {type(exc).__name__}: {exc}"
    else:
        csv_error_msg = "Loaded successfully"
    finally:
        csv_finally_msg = "CSV error check completed in finally block."

    return {
        "unit_number": 2,
        "title": "Command-Line Arguments and Exception Handling",
        "concepts": [
            "argparse CLI flags (--student_id, --name, --marks, --study_hours)",
            "Custom Exception hierarchy (InvalidMarksError, NegativeStudyHoursError, InvalidDateError)",
            "try / except / else / finally control flow",
        ],
        "explanation": (
            "main.py uses argparse to accept student details from the terminal, validates them, "
            "and uses try/except/else/finally to gracefully handle invalid marks, negative study hours, "
            "malformed dates, missing student details, and invalid CSV files."
        ),
        "used_in": "main.py & modules/exceptions.py",
        "source_file": "main.py",
        "line_explanations": [
            {"lines": "parser.add_argument('--student_id', type=int, required=True)", "meaning": "Defines mandatory CLI arguments via argparse."},
            {"lines": "except (MissingStudentDetailsError, InvalidMarksError, ...) as err", "meaning": "Catches specific domain validation errors cleanly."},
            {"lines": "else: ... finally:", "meaning": "else runs only when no exception occurred; finally always runs for cleanup."},
        ],
        "sample_input": {
            "cli_command": f"python main.py --student_id {student_id} --name \"{name}\" --marks 44 88 76 --study_hours 4.5"
        },
        "expected_output": "Valid CLI succeeds in else block; invalid inputs trigger custom exceptions and finally cleanup.",
        "actual_output": {
            "valid_cli_execution": valid_cli_result,
            "invalid_marks_test": invalid_marks_result,
            "negative_hours_test": negative_hours_result,
            "invalid_date_test": invalid_date_result,
            "invalid_csv_test": {"caught": csv_error_msg, "finally": csv_finally_msg},
        },
        "success": True,
    }

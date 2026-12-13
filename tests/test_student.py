"""Tests for Student, Person inheritance, AcademicRecord, CLI, and invalid input handling."""
import pytest

from main import run_cli
from models.student import AcademicRecord, BaseRecord, Person, Student
from models.study_session import StudySession
from modules.exceptions import (
    InvalidDateError,
    InvalidMarksError,
    MissingStudentDetailsError,
    NegativeStudyHoursError,
)


def test_student_inheritance_and_methods():
    student = Student(
        name="Rahul Sharma",
        roll_number="CS24B101",
        semester=3,
        email="rahul@college.edu",
        daily_target_hours=4.0,
        student_id=1,
    )
    assert isinstance(student, Person)
    assert issubclass(Student, Person)
    assert "CS24B101" in student.get_identity()
    assert student.calculate_weekly_target() == 28.0


def test_academic_record_inheritance_and_calculations():
    rec = AcademicRecord(
        student_id=1,
        subject_name="Python Programming",
        internal_marks=27,
        assignment_marks=18,
        test_marks=43,
        max_marks=100,
    )
    assert isinstance(rec, BaseRecord)
    assert rec.total_marks() == 88.0
    assert rec.percentage() == 88.0
    assert rec.grade() == "A"


def test_invalid_inputs_raise_custom_exceptions():
    with pytest.raises(MissingStudentDetailsError):
        Student(name="", roll_number="CS24B101")

    with pytest.raises(InvalidMarksError):
        AcademicRecord(1, "Math", internal_marks=-5, assignment_marks=10, test_marks=20, max_marks=100)

    with pytest.raises(InvalidMarksError):
        AcademicRecord(1, "Math", internal_marks=50, assignment_marks=30, test_marks=40, max_marks=100)

    with pytest.raises(NegativeStudyHoursError):
        StudySession(1, 1, "2026-12-13", "17:00", duration_hours=-2.0)

    with pytest.raises(InvalidDateError):
        StudySession(1, 1, "13/12/2026", "17:00", duration_hours=2.0)


def test_cli_valid_and_invalid_arguments():
    ok = run_cli(["--student_id", "101", "--name", "Rahul", "--marks", "80", "90", "--study_hours", "4"])
    assert ok["status"] == "success"
    assert ok["average_marks"] == 85.0
    assert ok["grade"] == "A"

    bad = run_cli(["--student_id", "101", "--name", "Rahul", "--marks", "150"])
    assert bad["status"] == "error"
    assert "InvalidMarksError" in bad["error"]

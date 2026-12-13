"""
Student and AcademicRecord models demonstrating:
- Unit 6: Classes and Constructors
- Unit 7: Inheritance (Person -> Student, BaseRecord -> AcademicRecord)
"""
from datetime import datetime
from modules.exceptions import InvalidMarksError, MissingStudentDetailsError


class Person:
    """Base parent class representing a person in the academic system."""

    def __init__(self, name: str, email: str = ""):
        if not name or not str(name).strip():
            raise MissingStudentDetailsError("Person name cannot be empty.")
        self.name = str(name).strip()
        self.email = str(email or "").strip()

    def get_identity(self) -> str:
        """Return formatted identity string."""
        return f"{self.name} ({self.email})" if self.email else self.name

    def to_dict(self) -> dict:
        return {"name": self.name, "email": self.email}


class Student(Person):
    """Child class inheriting from Person, adding student-specific attributes."""

    def __init__(
        self,
        name: str,
        roll_number: str,
        semester: int = 3,
        branch: str = "Computer Science & Engineering",
        email: str = "",
        daily_target_hours: float = 4.0,
        student_id: int | None = None,
        is_demo: bool = False,
    ):
        super().__init__(name=name, email=email)
        if not roll_number or not str(roll_number).strip():
            raise MissingStudentDetailsError("Roll number cannot be empty.")
        self.student_id = student_id
        self.roll_number = str(roll_number).strip()
        self.semester = int(semester)
        self.branch = str(branch).strip()
        self.daily_target_hours = float(daily_target_hours)
        self.is_demo = bool(is_demo)

    def get_identity(self) -> str:
        """Override parent method to include roll number and semester."""
        return f"{self.name} [{self.roll_number}] - Sem {self.semester}"

    def calculate_weekly_target(self) -> float:
        """Return weekly target study hours based on daily target."""
        return round(self.daily_target_hours * 7, 2)

    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update(
            {
                "student_id": self.student_id,
                "roll_number": self.roll_number,
                "semester": self.semester,
                "branch": self.branch,
                "daily_target_hours": self.daily_target_hours,
                "weekly_target_hours": self.calculate_weekly_target(),
                "is_demo": self.is_demo,
            }
        )
        return data


class BaseRecord:
    """Base class for timestamped academic records."""

    def __init__(self, student_id: int, record_date: str | None = None):
        self.student_id = student_id
        self.record_date = record_date or datetime.now().strftime("%Y-%m-%d")

    def summary_tag(self) -> str:
        return f"Student#{self.student_id} @ {self.record_date}"


class AcademicRecord(BaseRecord):
    """Derived class representing subject marks and performance computation."""

    def __init__(
        self,
        student_id: int,
        subject_name: str,
        internal_marks: float,
        assignment_marks: float,
        test_marks: float,
        max_marks: float = 100.0,
        record_date: str | None = None,
        mark_id: int | None = None,
    ):
        super().__init__(student_id=student_id, record_date=record_date)
        self.mark_id = mark_id
        self.subject_name = subject_name
        self.internal_marks = float(internal_marks)
        self.assignment_marks = float(assignment_marks)
        self.test_marks = float(test_marks)
        self.max_marks = float(max_marks)
        self._validate()

    def _validate(self) -> None:
        if self.max_marks <= 0:
            raise InvalidMarksError("Maximum marks must be greater than 0.")
        for label, val in (
            ("Internal marks", self.internal_marks),
            ("Assignment marks", self.assignment_marks),
            ("Test marks", self.test_marks),
        ):
            if val < 0:
                raise InvalidMarksError(f"{label} cannot be negative.")
        if self.total_marks() > self.max_marks:
            raise InvalidMarksError(
                f"Total marks ({self.total_marks()}) cannot exceed maximum marks ({self.max_marks})."
            )

    def total_marks(self) -> float:
        return round(self.internal_marks + self.assignment_marks + self.test_marks, 2)

    def percentage(self) -> float:
        return round((self.total_marks() / self.max_marks) * 100.0, 2)

    def grade(self) -> str:
        pct = self.percentage()
        if pct >= 90:
            return "A+"
        if pct >= 80:
            return "A"
        if pct >= 70:
            return "B+"
        if pct >= 60:
            return "B"
        if pct >= 50:
            return "C"
        if pct >= 40:
            return "D"
        return "F"

    def to_dict(self) -> dict:
        return {
            "mark_id": self.mark_id,
            "student_id": self.student_id,
            "subject_name": self.subject_name,
            "internal_marks": self.internal_marks,
            "assignment_marks": self.assignment_marks,
            "test_marks": self.test_marks,
            "max_marks": self.max_marks,
            "total_marks": self.total_marks(),
            "percentage": self.percentage(),
            "grade": self.grade(),
            "record_date": self.record_date,
            "summary_tag": self.summary_tag(),
        }

"""
Subject model demonstrating Unit 6: Classes and Constructors.
"""
from modules.exceptions import NegativeStudyHoursError


class Subject:
    """Represents an academic subject enrolled by a student."""

    def __init__(
        self,
        subject_name: str,
        subject_code: str,
        student_id: int,
        credits: int = 4,
        weekly_target_hours: float = 5.0,
        subject_id: int | None = None,
        is_demo: bool = False,
    ):
        if not subject_name or not str(subject_name).strip():
            raise ValueError("Subject name is required.")
        if float(weekly_target_hours) <= 0:
            raise NegativeStudyHoursError("Weekly target hours must be positive.")

        self.subject_id = subject_id
        self.student_id = student_id
        self.subject_name = str(subject_name).strip()
        self.subject_code = str(subject_code or "SUB101").strip().upper()
        self.credits = int(credits)
        self.weekly_target_hours = float(weekly_target_hours)
        self.is_demo = bool(is_demo)

    def to_dict(self) -> dict:
        return {
            "subject_id": self.subject_id,
            "student_id": self.student_id,
            "subject_name": self.subject_name,
            "subject_code": self.subject_code,
            "credits": self.credits,
            "weekly_target_hours": self.weekly_target_hours,
            "is_demo": self.is_demo,
        }

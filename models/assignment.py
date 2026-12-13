"""
Assignment model demonstrating Unit 6: Classes and Constructors.
"""
from datetime import datetime, date
from modules.exceptions import InvalidDateError


class Assignment:
    """Represents an academic assignment with deadline, priority, and status."""

    VALID_PRIORITIES = ("Low", "Medium", "High")
    VALID_STATUSES = ("Pending", "Completed")

    def __init__(
        self,
        student_id: int,
        subject_id: int,
        title: str,
        due_date: str,
        priority: str = "Medium",
        status: str = "Pending",
        description: str = "",
        assignment_id: int | None = None,
        subject_name: str = "",
        is_demo: bool = False,
    ):
        if not title or not str(title).strip():
            raise ValueError("Assignment title cannot be empty.")
        self._validate_date(due_date)
        if priority not in self.VALID_PRIORITIES:
            raise ValueError(f"Priority must be one of {self.VALID_PRIORITIES}.")
        if status not in self.VALID_STATUSES:
            raise ValueError(f"Status must be one of {self.VALID_STATUSES}.")

        self.assignment_id = assignment_id
        self.student_id = student_id
        self.subject_id = subject_id
        self.subject_name = subject_name
        self.title = str(title).strip()
        self.description = str(description or "").strip()
        self.due_date = due_date
        self.priority = priority
        self.status = status
        self.is_demo = bool(is_demo)

    @staticmethod
    def _validate_date(date_str: str) -> date:
        try:
            return datetime.strptime(str(date_str), "%Y-%m-%d").date()
        except ValueError as exc:
            raise InvalidDateError(
                f"Invalid due date '{date_str}'. Expected YYYY-MM-DD."
            ) from exc

    def days_remaining(self, reference_date: date | None = None) -> int:
        ref = reference_date or date.today()
        due = datetime.strptime(self.due_date, "%Y-%m-%d").date()
        return (due - ref).days

    def is_overdue(self, reference_date: date | None = None) -> bool:
        return self.status == "Pending" and self.days_remaining(reference_date) < 0

    def is_approaching(
        self, within_days: int = 3, reference_date: date | None = None
    ) -> bool:
        rem = self.days_remaining(reference_date)
        return self.status == "Pending" and 0 <= rem <= within_days

    def to_dict(self) -> dict:
        rem = self.days_remaining()
        return {
            "assignment_id": self.assignment_id,
            "student_id": self.student_id,
            "subject_id": self.subject_id,
            "subject_name": self.subject_name,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "priority": self.priority,
            "status": self.status,
            "days_remaining": rem,
            "is_overdue": self.is_overdue(),
            "is_approaching": self.is_approaching(),
            "is_demo": self.is_demo,
        }

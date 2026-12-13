"""
StudySession model demonstrating Unit 6: Classes and Constructors.
"""
from datetime import datetime
from modules.exceptions import InvalidDateError, NegativeStudyHoursError


class StudySession:
    """Represents a planned or completed study session."""

    VALID_STATUSES = ("Planned", "Completed")

    def __init__(
        self,
        student_id: int,
        subject_id: int,
        session_date: str,
        start_time: str,
        duration_hours: float,
        planned_hours: float | None = None,
        topic: str = "",
        status: str = "Planned",
        session_id: int | None = None,
        subject_name: str = "",
        is_demo: bool = False,
    ):
        try:
            datetime.strptime(str(session_date), "%Y-%m-%d")
        except ValueError as exc:
            raise InvalidDateError(
                f"Invalid session date '{session_date}'. Expected YYYY-MM-DD."
            ) from exc

        dur = float(duration_hours)
        if dur <= 0 or dur > 16:
            raise NegativeStudyHoursError(
                "Study duration must be greater than 0 and at most 16 hours."
            )
        if status not in self.VALID_STATUSES:
            raise ValueError(f"Status must be one of {self.VALID_STATUSES}.")

        self.session_id = session_id
        self.student_id = student_id
        self.subject_id = subject_id
        self.subject_name = subject_name
        self.session_date = session_date
        self.start_time = start_time
        self.duration_hours = round(dur, 2)
        self.planned_hours = round(
            float(planned_hours if planned_hours is not None else dur), 2
        )
        self.topic = str(topic or "").strip()
        self.status = status
        self.is_demo = bool(is_demo)

    def mark_completed(self) -> None:
        self.status = "Completed"

    def to_dict(self) -> dict:
        return {
            "session_id": self.session_id,
            "student_id": self.student_id,
            "subject_id": self.subject_id,
            "subject_name": self.subject_name,
            "session_date": self.session_date,
            "start_time": self.start_time,
            "duration_hours": self.duration_hours,
            "planned_hours": self.planned_hours,
            "topic": self.topic,
            "status": self.status,
            "is_demo": self.is_demo,
        }

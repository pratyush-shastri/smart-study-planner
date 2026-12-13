"""
Iterators and Generators module (Unit 3).
- StudySessionIterator: custom iterator class implementing __iter__ and __next__
- weak_subjects_generator: yields subjects/students below a threshold
- daily_schedule_generator: yields structured daily study slots
"""
from typing import Any, Generator


class StudySessionIterator:
    """Custom iterator class to traverse study sessions sequentially."""

    def __init__(self, sessions: list[dict[str, Any]]):
        self._sessions = list(sessions)
        self._index = 0

    def __iter__(self) -> "StudySessionIterator":
        self._index = 0
        return self

    def __next__(self) -> dict[str, Any]:
        if self._index >= len(self._sessions):
            raise StopIteration
        session = self._sessions[self._index]
        self._index += 1
        return {
            "order": self._index,
            "date": session.get("session_date"),
            "time": session.get("start_time"),
            "subject": session.get("subject_name", f"Subject#{session.get('subject_id')}"),
            "duration_hours": session.get("duration_hours"),
            "status": session.get("status"),
        }


def weak_subjects_generator(
    marks_records: list[dict[str, Any]], threshold: float = 60.0
) -> Generator[dict[str, Any], None, None]:
    """Generator yielding subjects whose percentage is strictly below threshold."""
    for record in marks_records:
        max_m = float(record.get("max_marks", 100.0))
        if max_m <= 0:
            continue
        total = (
            float(record.get("internal_marks", 0))
            + float(record.get("assignment_marks", 0))
            + float(record.get("test_marks", 0))
        )
        pct = round((total / max_m) * 100.0, 2)
        if pct < float(threshold):
            yield {
                "subject": record.get("subject_name", "Unknown"),
                "percentage": pct,
                "deficit": round(float(threshold) - pct, 2),
            }


def daily_schedule_generator(
    subjects: list[str],
    start_hour: int = 17,
    hours_per_slot: float = 1.5,
) -> Generator[dict[str, Any], None, None]:
    """Generator producing daily evening study timetable slots for given subjects."""
    current_minutes = int(start_hour) * 60
    slot_minutes = int(round(float(hours_per_slot) * 60))
    for index, subject in enumerate(subjects, start=1):
        start_h, start_m = divmod(current_minutes, 60)
        end_minutes = current_minutes + slot_minutes
        end_h, end_m = divmod(end_minutes, 60)
        yield {
            "slot": index,
            "subject": subject,
            "start_time": f"{start_h % 24:02d}:{start_m:02d}",
            "end_time": f"{end_h % 24:02d}:{end_m:02d}",
            "duration_hours": float(hours_per_slot),
        }
        current_minutes = end_minutes + 15  # 15-minute break between slots

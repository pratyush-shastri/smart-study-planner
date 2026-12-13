"""
UNIT 3: Iterators and Generators.
Demonstrates StudySessionIterator (__iter__ / __next__), weak_subjects_generator,
and daily_schedule_generator.
"""
from modules.iterators_generators import (
    StudySessionIterator,
    daily_schedule_generator,
    weak_subjects_generator,
)


def run_demo(custom_input: dict | None = None) -> dict:
    threshold = float((custom_input or {}).get("threshold", 60.0))

    sample_sessions = [
        {"session_date": "2026-12-13", "start_time": "17:00", "subject_name": "Mathematics", "duration_hours": 2.0, "status": "Completed"},
        {"session_date": "2026-12-13", "start_time": "19:30", "subject_name": "Physics", "duration_hours": 1.5, "status": "Planned"},
        {"session_date": "2026-12-14", "start_time": "18:00", "subject_name": "Python Programming", "duration_hours": 1.5, "status": "Planned"},
    ]
    iterator = StudySessionIterator(sample_sessions)
    iterated_sessions = list(iterator)

    sample_marks = [
        {"subject_name": "Mathematics", "internal_marks": 13, "assignment_marks": 10, "test_marks": 21, "max_marks": 100},
        {"subject_name": "Python Programming", "internal_marks": 27, "assignment_marks": 18, "test_marks": 43, "max_marks": 100},
        {"subject_name": "Physics", "internal_marks": 17, "assignment_marks": 12, "test_marks": 29, "max_marks": 100},
        {"subject_name": "Engineering Mechanics", "internal_marks": 19, "assignment_marks": 13, "test_marks": 32, "max_marks": 100},
    ]
    weak_list = list(weak_subjects_generator(sample_marks, threshold=threshold))

    weak_names = [w["subject"] for w in weak_list] or ["Mathematics", "Physics"]
    generated_schedule = list(daily_schedule_generator(weak_names, start_hour=17, hours_per_slot=1.5))

    return {
        "unit_number": 3,
        "title": "Iterators and Generators",
        "concepts": [
            "Custom Iterator Protocol (__iter__ and __next__)",
            "StopIteration termination",
            "Lazy Generator functions with yield",
        ],
        "explanation": (
            "StudySessionIterator traverses study sessions lazily using __iter__ and __next__. "
            "weak_subjects_generator yields only subjects below the percentage threshold, and "
            "daily_schedule_generator yields evening timetable slots with 15-minute breaks."
        ),
        "used_in": "modules/iterators_generators.py",
        "source_file": "modules/iterators_generators.py",
        "line_explanations": [
            {"lines": "class StudySessionIterator: def __iter__ / def __next__", "meaning": "Implements Python's iterator protocol and raises StopIteration at the end."},
            {"lines": "def weak_subjects_generator(...): yield {...}", "meaning": "Lazily yields subjects whose percentage falls below threshold."},
            {"lines": "def daily_schedule_generator(...): yield {...}", "meaning": "Generates non-overlapping daily study time slots on demand."},
        ],
        "sample_input": {
            "weak_threshold": threshold,
            "session_count": len(sample_sessions),
            "marks_evaluated": len(sample_marks),
        },
        "expected_output": f"3 iterated sessions, weak subjects below {threshold}%, and generated daily slots.",
        "actual_output": {
            "StudySessionIterator_output": iterated_sessions,
            "weak_subjects_generator_output": weak_list,
            "daily_schedule_generator_output": generated_schedule,
        },
        "success": True,
    }

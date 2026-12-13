"""
UNIT 9: Threads and Multithreading.
Runs three actual Python threads (DeadlineMonitorThread, PerformanceStatsThread,
ReminderGeneratorThread) synchronized with threading.Lock.
"""
from datetime import date, timedelta
from modules.threading_demo import run_multithreaded_analysis


def run_demo(custom_input: dict | None = None) -> dict:
    today = date.today()
    sample_assignments = [
        {"title": "Linear Algebra Problem Set", "due_date": (today + timedelta(days=2)).strftime("%Y-%m-%d"), "status": "Pending"},
        {"title": "SQL Normalization Lab", "due_date": (today - timedelta(days=1)).strftime("%Y-%m-%d"), "status": "Pending"},
        {"title": "NumPy Lab 4", "due_date": (today - timedelta(days=3)).strftime("%Y-%m-%d"), "status": "Completed"},
    ]
    sample_marks = [
        {"subject_name": "Mathematics", "internal_marks": 13, "assignment_marks": 10, "test_marks": 21, "max_marks": 100},
        {"subject_name": "Python Programming", "internal_marks": 27, "assignment_marks": 18, "test_marks": 43, "max_marks": 100},
        {"subject_name": "Physics", "internal_marks": 17, "assignment_marks": 12, "test_marks": 29, "max_marks": 100},
    ]
    sample_sessions = [
        {"subject_name": "Engineering Mechanics", "session_date": today.strftime("%Y-%m-%d"), "start_time": "19:30", "duration_hours": 1.5, "status": "Planned"},
        {"subject_name": "Physics", "session_date": (today + timedelta(days=1)).strftime("%Y-%m-%d"), "start_time": "18:00", "duration_hours": 2.0, "status": "Planned"},
    ]

    result = run_multithreaded_analysis(sample_assignments, sample_marks, sample_sessions)

    return {
        "unit_number": 9,
        "title": "Threads and Multithreading",
        "concepts": [
            "threading.Thread creation with custom thread names",
            "Concurrent execution (.start() and .join())",
            "Thread-safe shared state via threading.Lock",
        ],
        "explanation": (
            "Launches 3 concurrent worker threads: DeadlineMonitorThread, PerformanceStatsThread, "
            "and ReminderGeneratorThread. Each records its thread name, OS thread ID, and status "
            "into a shared log protected by a Lock."
        ),
        "used_in": "modules/threading_demo.py",
        "source_file": "modules/threading_demo.py",
        "line_explanations": [
            {"lines": "t1 = threading.Thread(target=monitor_deadlines, name='DeadlineMonitorThread')", "meaning": "Creates a named Python thread targeting a monitoring function."},
            {"lines": "with lock: execution_logs.append(...)", "meaning": "Mutex lock ensures race-free writes to shared log and result dictionaries."},
            {"lines": "for t in threads: t.join()", "meaning": "Blocks the main thread until all 3 worker threads finish execution."},
        ],
        "sample_input": {
            "assignments": len(sample_assignments),
            "marks_records": len(sample_marks),
            "study_sessions": len(sample_sessions),
        },
        "expected_output": "All 3 named threads complete concurrently and return deadline alerts, stats, and reminders.",
        "actual_output": result,
        "success": True,
    }

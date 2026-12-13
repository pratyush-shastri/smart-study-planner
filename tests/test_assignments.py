"""Tests for assignment management, study schedule generation, multithreading & concurrency."""
from datetime import date, timedelta

from modules.assignment_manager import AssignmentManager
from modules.concurrency_demo import run_producer_consumer_demo
from modules.study_planner import StudyPlanner
from modules.threading_demo import run_multithreaded_analysis


def test_assignment_manager_overdue_upcoming_and_sets():
    ref = date(2026, 12, 13)
    assignments = [
        {"assignment_id": 1, "title": "Math Set", "subject_name": "Math", "due_date": "2026-12-15", "priority": "High", "status": "Pending"},
        {"assignment_id": 2, "title": "DBMS Lab", "subject_name": "DBMS", "due_date": "2026-12-11", "priority": "Medium", "status": "Pending"},
        {"assignment_id": 3, "title": "Python Lab", "subject_name": "Python", "due_date": "2026-12-10", "priority": "Low", "status": "Completed"},
    ]
    info = AssignmentManager(assignments, reference_date=ref).enrich()
    assert info["completed_count"] == 1
    assert info["pending_count"] == 2
    assert info["overdue_count"] == 1
    assert len(info["approaching_warnings"]) == 1
    assert info["set_summary"]["remaining_difference"] == ["DBMS Lab", "Math Set"]


def test_study_planner_weak_subject_allocation():
    subjects = [
        {"subject_id": 1, "subject_name": "Math", "subject_code": "MA301", "weekly_target_hours": 5},
        {"subject_id": 2, "subject_name": "Python", "subject_code": "CS302", "weekly_target_hours": 5},
    ]
    marks = [
        {"subject_id": 1, "internal_marks": 12, "assignment_marks": 8, "test_marks": 20, "max_marks": 100},  # 40%
        {"subject_id": 2, "internal_marks": 27, "assignment_marks": 18, "test_marks": 45, "max_marks": 100}, # 90%
    ]
    planner = StudyPlanner(subjects, marks, [])
    suggestions = planner.suggest_weak_subject_allocation(available_weekly_hours=20.0)
    assert suggestions[0]["subject_name"] == "Math"
    assert suggestions[0]["suggested_weekly_hours"] > suggestions[1]["suggested_weekly_hours"]


def test_multithreading_and_concurrency():
    today = date.today().strftime("%Y-%m-%d")
    mt_res = run_multithreaded_analysis(
        [{"title": "HW1", "due_date": today, "status": "Pending"}],
        [{"subject_name": "Math", "internal_marks": 15, "assignment_marks": 10, "test_marks": 20, "max_marks": 100}],
        [{"subject_name": "Math", "session_date": today, "start_time": "17:00", "duration_hours": 1.5, "status": "Planned"}],
    )
    assert len(mt_res["threads"]) == 3
    assert all(t["status"] == "Finished" for t in mt_res["threads"])

    pc_res = run_producer_consumer_demo(tasks_to_produce=["T1", "T2", "T3", "T4"], buffer_capacity=2, num_consumers=2)
    assert pc_res["total_produced"] == 4
    assert pc_res["total_processed"] == 4

"""
Demo Data Loader & Resetter for realistic project demonstration.
Creates Rahul Sharma (3rd-semester engineering student) with 5 subjects,
marks, assignments, study sessions, and activity logs marked with is_demo=1.
"""
from datetime import date, timedelta
from database.sqlite_db import SQLiteDatabase


def load_demo_data(db: SQLiteDatabase) -> int:
    """Reset existing demo data and populate fresh realistic records for Rahul Sharma."""
    db.delete_demo_records()

    # Check if roll_number already exists from non-demo; if so, keep unique
    existing = db.get_student_by_roll("CS24B101")
    if existing:
        db.delete_student(existing["student_id"])

    student_id = db.create_student(
        roll_number="CS24B101",
        name="Rahul Sharma",
        email="rahul.sharma@engcollege.edu",
        semester=3,
        branch="Computer Science & Engineering",
        daily_target_hours=4.0,
        is_demo=1,
    )

    today = date.today()
    monday = today - timedelta(days=today.weekday())

    subjects_seed = [
        # code, name, credits, target_hrs, internal(30), assign(20), test(50)
        ("MA301", "Mathematics", 4, 6.0, 13.0, 10.0, 21.0),                 # 44% (Weak)
        ("CS302", "Python Programming", 4, 5.0, 27.0, 18.0, 43.0),          # 88% (Strong)
        ("CS303", "Database Management Systems", 4, 4.5, 23.0, 16.0, 37.0), # 76% (Strong)
        ("PH301", "Physics", 3, 5.0, 17.0, 12.0, 29.0),                     # 58% (Weak)
        ("ME304", "Engineering Mechanics", 3, 4.0, 19.0, 13.0, 32.0),       # 64% (Moderate)
    ]

    subject_ids: dict[str, int] = {}
    for code, name, credits, target_hrs, internal, assign_m, test_m in subjects_seed:
        sid = db.create_subject(
            student_id=student_id,
            subject_code=code,
            subject_name=name,
            credits=credits,
            weekly_target_hours=target_hrs,
            is_demo=1,
        )
        subject_ids[name] = sid
        db.create_or_update_mark(
            student_id=student_id,
            subject_id=sid,
            internal_marks=internal,
            assignment_marks=assign_m,
            test_marks=test_m,
            max_marks=100.0,
            exam_date=(today - timedelta(days=5)).strftime("%Y-%m-%d"),
            is_demo=1,
        )

    assignments_seed = [
        (
            "Mathematics",
            "Linear Algebra & Eigenvalues Problem Set",
            "Solve 20 matrix diagonalization and rank problems from Module 3.",
            (today + timedelta(days=2)).strftime("%Y-%m-%d"),
            "High",
            "Pending",
        ),
        (
            "Python Programming",
            "APP Open-Ended Project Report & Code Lab",
            "Document all 12 Advanced Python Programming units with test cases.",
            (today + timedelta(days=4)).strftime("%Y-%m-%d"),
            "High",
            "Pending",
        ),
        (
            "Database Management Systems",
            "SQL Normalization & ER Diagram Lab",
            "Convert library schema to BCNF and write parameterized SQL queries.",
            (today - timedelta(days=1)).strftime("%Y-%m-%d"),
            "Medium",
            "Pending",
        ),
        (
            "Physics",
            "Quantum Mechanics Lab Observation",
            "Plot photoelectric effect observations and compute Planck constant.",
            (today + timedelta(days=6)).strftime("%Y-%m-%d"),
            "Low",
            "Pending",
        ),
        (
            "Python Programming",
            "NumPy Matrix & CSV Analysis Lab 4",
            "Implement 2D array slicing, boolean indexing, and transpose operations.",
            (today - timedelta(days=3)).strftime("%Y-%m-%d"),
            "Medium",
            "Completed",
        ),
        (
            "Engineering Mechanics",
            "Truss Analysis Assignment 2",
            "Compute axial forces using method of joints for 5-member truss.",
            (today - timedelta(days=6)).strftime("%Y-%m-%d"),
            "Medium",
            "Completed",
        ),
    ]

    for subj_name, title, desc, due, prio, status in assignments_seed:
        db.create_assignment(
            student_id=student_id,
            subject_id=subject_ids[subj_name],
            title=title,
            description=desc,
            due_date=due,
            priority=prio,
            status=status,
            is_demo=1,
        )

    sessions_seed = [
        ("Mathematics", (monday + timedelta(days=0)).strftime("%Y-%m-%d"), "17:00", 2.0, 2.0, "Differential Equations Practice", "Completed"),
        ("Python Programming", (monday + timedelta(days=0)).strftime("%Y-%m-%d"), "19:30", 1.5, 1.5, "OOP & Inheritance Exercises", "Completed"),
        ("Physics", (monday + timedelta(days=1)).strftime("%Y-%m-%d"), "18:00", 1.5, 2.0, "Wave Optics Numericals", "Completed"),
        ("Database Management Systems", (monday + timedelta(days=2)).strftime("%Y-%m-%d"), "17:30", 2.0, 2.0, "SQL Joins & Indexing", "Completed"),
        ("Mathematics", today.strftime("%Y-%m-%d"), "17:00", 2.0, 2.0, "Matrix Algebra & Weak Topic Drill", "Completed"),
        ("Engineering Mechanics", today.strftime("%Y-%m-%d"), "19:30", 1.5, 1.5, "Moment of Inertia Problems", "Planned"),
        ("Physics", (today + timedelta(days=1)).strftime("%Y-%m-%d"), "18:00", 2.0, 2.0, "Quantum Mechanics Revision", "Planned"),
        ("Python Programming", (today + timedelta(days=2)).strftime("%Y-%m-%d"), "19:00", 1.5, 1.5, "Multithreading & Producer-Consumer Lab", "Planned"),
    ]

    for subj_name, s_date, s_time, dur, planned, topic, status in sessions_seed:
        db.create_study_session(
            student_id=student_id,
            subject_id=subject_ids[subj_name],
            session_date=s_date,
            start_time=s_time,
            duration_hours=dur,
            planned_hours=planned,
            topic=topic,
            status=status,
            is_demo=1,
        )

    db.log_activity(student_id, "DEMO", "Loaded sample academic profile for Rahul Sharma.", is_demo=1)
    db.log_activity(student_id, "MARKS", "Recorded semester marks for 5 core engineering subjects.", is_demo=1)
    db.log_activity(student_id, "ALERT", "Mathematics (44%) and Physics (58%) flagged for extra study hours.", is_demo=1)
    return student_id


def reset_demo_data(db: SQLiteDatabase) -> dict[str, int]:
    """Delete all demo records while preserving user-created students."""
    return db.delete_demo_records()

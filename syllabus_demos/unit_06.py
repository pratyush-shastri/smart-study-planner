"""
UNIT 6: Classes and Constructors.
Demonstrates instantiating Student, Subject, Assignment, StudySession,
and PerformanceAnalyzer using __init__ constructors and calling instance methods.
"""
from datetime import date, timedelta
from models.assignment import Assignment
from models.student import Student
from models.study_session import StudySession
from models.subject import Subject
from modules.performance_analyzer import PerformanceAnalyzer


def run_demo(custom_input: dict | None = None) -> dict:
    name = (custom_input or {}).get("name", "Rahul Sharma")
    student = Student(
        name=name,
        roll_number="CS24B101",
        semester=3,
        branch="Computer Science & Engineering",
        email="rahul.sharma@engcollege.edu",
        daily_target_hours=4.0,
        student_id=101,
    )
    subject = Subject(
        subject_name="Mathematics",
        subject_code="MA301",
        student_id=101,
        credits=4,
        weekly_target_hours=6.0,
        subject_id=1,
    )
    due = (date.today() + timedelta(days=2)).strftime("%Y-%m-%d")
    assignment = Assignment(
        student_id=101,
        subject_id=1,
        title="Linear Algebra Problem Set",
        due_date=due,
        priority="High",
        status="Pending",
        subject_name="Mathematics",
    )
    session = StudySession(
        student_id=101,
        subject_id=1,
        session_date=date.today().strftime("%Y-%m-%d"),
        start_time="17:00",
        duration_hours=2.0,
        topic="Eigenvalues & Diagonalization",
        status="Planned",
        subject_name="Mathematics",
    )
    session.mark_completed()

    analyzer = PerformanceAnalyzer(
        [
            {
                "student_id": 101,
                "subject_id": 1,
                "subject_name": "Mathematics",
                "internal_marks": 13,
                "assignment_marks": 10,
                "test_marks": 21,
                "max_marks": 100,
                "exam_date": date.today().strftime("%Y-%m-%d"),
            }
        ]
    )
    analysis = analyzer.analyze_overall()

    return {
        "unit_number": 6,
        "title": "Classes and Constructors",
        "concepts": [
            "Class definitions & encapsulation",
            "Parameterized __init__ constructors with input validation",
            "Instance methods (mark_completed, days_remaining, analyze_overall)",
        ],
        "explanation": (
            "Core domain entities — Student, Subject, Assignment, StudySession, and PerformanceAnalyzer — "
            "are modeled as Python classes whose __init__ constructors validate state and expose clean methods."
        ),
        "used_in": "models/student.py, models/subject.py, models/assignment.py, models/study_session.py",
        "source_file": "models/assignment.py",
        "line_explanations": [
            {"lines": "def __init__(self, student_id, subject_id, title, ...)", "meaning": "Constructor initializes attributes and validates date, priority, and status."},
            {"lines": "session.mark_completed()", "meaning": "Mutates object state cleanly through an instance method."},
            {"lines": "analyzer.analyze_overall()", "meaning": "Aggregates academic performance inside PerformanceAnalyzer."},
        ],
        "sample_input": {"student_name": name, "subject": "Mathematics (MA301)", "due_date": due},
        "expected_output": "5 domain objects instantiated and serialized via .to_dict() with computed metrics.",
        "actual_output": {
            "student_object": student.to_dict(),
            "subject_object": subject.to_dict(),
            "assignment_object": assignment.to_dict(),
            "study_session_after_complete": session.to_dict(),
            "performance_analyzer_summary": {
                "overall_percentage": analysis["overall_percentage"],
                "overall_grade": analysis["overall_grade"],
                "weak_subjects_count": len(analysis["weak_subjects"]),
            },
        },
        "success": True,
    }

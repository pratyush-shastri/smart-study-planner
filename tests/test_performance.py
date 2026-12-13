"""Tests for marks/average/grade calculation, weak subjects, ABC polymorphism, NumPy & CSV."""
from modules.csv_analysis import load_csv_marks_matrix
from modules.iterators_generators import (
    StudySessionIterator,
    daily_schedule_generator,
    weak_subjects_generator,
)
from modules.numpy_analysis import analyze_marks_matrix
from modules.performance_analyzer import (
    AcademicAnalyzer,
    AssignmentAnalyzer,
    ExamMarksAnalyzer,
    InternalMarksAnalyzer,
    PerformanceAnalyzer,
)


def test_performance_analyzer_grade_and_weak_subjects():
    records = [
        {"student_id": 1, "subject_id": 1, "subject_name": "Mathematics", "internal_marks": 13, "assignment_marks": 10, "test_marks": 21, "max_marks": 100},
        {"student_id": 1, "subject_id": 2, "subject_name": "Python", "internal_marks": 27, "assignment_marks": 18, "test_marks": 43, "max_marks": 100},
        {"student_id": 1, "subject_id": 3, "subject_name": "Physics", "internal_marks": 17, "assignment_marks": 12, "test_marks": 29, "max_marks": 100},
    ]
    analyzer = PerformanceAnalyzer(records, weak_threshold=60.0, strong_threshold=75.0)
    summary = analyzer.analyze_overall()

    assert summary["subject_count"] == 3
    assert summary["average_marks"] == 63.33
    assert summary["overall_percentage"] == 63.33
    assert summary["overall_grade"] == "B"
    weak_names = [w["subject_name"] for w in summary["weak_subjects"]]
    strong_names = [s["subject_name"] for s in summary["strong_subjects"]]
    assert "Mathematics" in weak_names
    assert "Physics" in weak_names
    assert "Python" in strong_names


def test_polymorphic_analyzers():
    records = [{"subject_name": "Math", "internal_marks": 24, "assignment_marks": 16, "test_marks": 40}]
    analyzers: list[AcademicAnalyzer] = [
        InternalMarksAnalyzer(),
        AssignmentAnalyzer(),
        ExamMarksAnalyzer(),
    ]
    results = [a.analyze(records) for a in analyzers]
    assert [r["average_pct"] for r in results] == [80.0, 80.0, 80.0]


def test_numpy_matrix_and_csv_analysis():
    mat = [[40, 80], [70, 90]]
    res = analyze_marks_matrix(mat, ["A", "B"], ["Math", "Python"], grace_marks=5, threshold=60)
    assert res["grace_applied_matrix"] == [[45.0, 85.0], [75.0, 95.0]]
    assert res["student_averages"] == [65.0, 85.0]
    assert len(res["students_above_threshold"]) == 2

    csv_res = load_csv_marks_matrix()
    assert csv_res["shape"] == [5, 5]
    assert csv_res["transpose_shape"] == [5, 5]
    assert csv_res["max_mark"] == 92.0


def test_iterators_and_generators():
    sessions = [
        {"session_date": "2026-12-13", "start_time": "17:00", "subject_name": "Math", "duration_hours": 2, "status": "Planned"},
        {"session_date": "2026-12-13", "start_time": "19:00", "subject_name": "Physics", "duration_hours": 1.5, "status": "Completed"},
    ]
    items = list(StudySessionIterator(sessions))
    assert len(items) == 2
    assert items[0]["order"] == 1

    weak = list(
        weak_subjects_generator(
            [{"subject_name": "Math", "internal_marks": 10, "assignment_marks": 10, "test_marks": 20, "max_marks": 100}],
            threshold=60.0,
        )
    )
    assert len(weak) == 1
    assert weak[0]["subject"] == "Math"

    slots = list(daily_schedule_generator(["Math", "Physics"], start_hour=17, hours_per_slot=1.5))
    assert len(slots) == 2
    assert slots[0]["start_time"] == "17:00"
    assert slots[0]["end_time"] == "18:30"

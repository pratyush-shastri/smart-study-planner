"""
Performance Analyzer module demonstrating:
- Unit 6: PerformanceAnalyzer class with constructor
- Unit 8: Data Abstraction (ABC AcademicAnalyzer) & Polymorphism
  (InternalMarksAnalyzer, AssignmentAnalyzer, ExamMarksAnalyzer)
"""
from abc import ABC, abstractmethod
from typing import Any

from models.student import AcademicRecord


class AcademicAnalyzer(ABC):
    """Abstract Base Class defining polymorphic academic analysis interface (Unit 8)."""

    def __init__(self, category_name: str, threshold: float = 60.0):
        self.category_name = category_name
        self.threshold = float(threshold)

    @abstractmethod
    def analyze(self, records: list[dict[str, Any]]) -> dict[str, Any]:
        """Analyze academic records and return structured metrics."""

    def classify_status(self, percentage: float) -> str:
        """Concrete helper inherited by all analyzer subclasses."""
        if percentage >= 75.0:
            return "Strong"
        if percentage >= self.threshold:
            return "Average"
        return "Weak"


class InternalMarksAnalyzer(AcademicAnalyzer):
    """Analyzes internal assessment marks across subjects."""

    def __init__(self, max_internal: float = 30.0, threshold: float = 60.0):
        super().__init__("Internal Assessment", threshold)
        self.max_internal = float(max_internal)

    def analyze(self, records: list[dict[str, Any]]) -> dict[str, Any]:
        if not records:
            return {"category": self.category_name, "average_pct": 0.0, "status": "No Data", "details": []}
        details = []
        pcts = []
        for r in records:
            score = float(r.get("internal_marks", 0))
            pct = round(min(100.0, (score / self.max_internal) * 100.0), 2) if self.max_internal > 0 else 0.0
            pcts.append(pct)
            details.append({"subject": r.get("subject_name", "Unknown"), "score": score, "pct": pct, "status": self.classify_status(pct)})
        avg_pct = round(sum(pcts) / len(pcts), 2)
        return {
            "category": self.category_name,
            "average_pct": avg_pct,
            "status": self.classify_status(avg_pct),
            "details": details,
        }


class AssignmentAnalyzer(AcademicAnalyzer):
    """Analyzes assignment marks and completion quality."""

    def __init__(self, max_assignment: float = 20.0, threshold: float = 60.0):
        super().__init__("Assignment Evaluation", threshold)
        self.max_assignment = float(max_assignment)

    def analyze(self, records: list[dict[str, Any]]) -> dict[str, Any]:
        if not records:
            return {"category": self.category_name, "average_pct": 0.0, "status": "No Data", "details": []}
        details = []
        pcts = []
        for r in records:
            score = float(r.get("assignment_marks", 0))
            pct = round(min(100.0, (score / self.max_assignment) * 100.0), 2) if self.max_assignment > 0 else 0.0
            pcts.append(pct)
            details.append({"subject": r.get("subject_name", "Unknown"), "score": score, "pct": pct, "status": self.classify_status(pct)})
        avg_pct = round(sum(pcts) / len(pcts), 2)
        return {
            "category": self.category_name,
            "average_pct": avg_pct,
            "status": self.classify_status(avg_pct),
            "details": details,
        }


class ExamMarksAnalyzer(AcademicAnalyzer):
    """Analyzes written test/exam marks across subjects."""

    def __init__(self, max_exam: float = 50.0, threshold: float = 60.0):
        super().__init__("Theory Test / Exam", threshold)
        self.max_exam = float(max_exam)

    def analyze(self, records: list[dict[str, Any]]) -> dict[str, Any]:
        if not records:
            return {"category": self.category_name, "average_pct": 0.0, "status": "No Data", "details": []}
        details = []
        pcts = []
        for r in records:
            score = float(r.get("test_marks", 0))
            pct = round(min(100.0, (score / self.max_exam) * 100.0), 2) if self.max_exam > 0 else 0.0
            pcts.append(pct)
            details.append({"subject": r.get("subject_name", "Unknown"), "score": score, "pct": pct, "status": self.classify_status(pct)})
        avg_pct = round(sum(pcts) / len(pcts), 2)
        return {
            "category": self.category_name,
            "average_pct": avg_pct,
            "status": self.classify_status(avg_pct),
            "details": details,
        }


class PerformanceAnalyzer:
    """
    Aggregates subject marks, calculates grades/percentages/averages,
    identifies weak & strong subjects, and runs polymorphic component analyzers.
    """

    def __init__(
        self,
        marks_records: list[dict[str, Any]],
        weak_threshold: float = 60.0,
        strong_threshold: float = 75.0,
    ):
        self.marks_records = marks_records
        self.weak_threshold = float(weak_threshold)
        self.strong_threshold = float(strong_threshold)

    @staticmethod
    def compute_grade(percentage: float) -> str:
        if percentage >= 90:
            return "A+"
        if percentage >= 80:
            return "A"
        if percentage >= 70:
            return "B+"
        if percentage >= 60:
            return "B"
        if percentage >= 50:
            return "C"
        if percentage >= 40:
            return "D"
        return "F"

    def analyze_overall(self) -> dict[str, Any]:
        """Compute subject-wise breakdown, overall percentage, weak & strong subjects."""
        subjects_summary = []
        weak_subjects = []
        strong_subjects = []
        total_obtained = 0.0
        total_max = 0.0

        for row in self.marks_records:
            rec = AcademicRecord(
                student_id=row["student_id"],
                subject_name=row["subject_name"],
                internal_marks=row["internal_marks"],
                assignment_marks=row["assignment_marks"],
                test_marks=row["test_marks"],
                max_marks=row["max_marks"],
                record_date=row.get("exam_date"),
                mark_id=row.get("mark_id"),
            )
            tot = rec.total_marks()
            pct = rec.percentage()
            grade = rec.grade()
            total_obtained += tot
            total_max += rec.max_marks

            if pct < self.weak_threshold:
                category = "Weak"
            elif pct >= self.strong_threshold:
                category = "Strong"
            else:
                category = "Moderate"

            item = {
                "mark_id": row.get("mark_id"),
                "subject_id": row.get("subject_id"),
                "subject_name": row["subject_name"],
                "subject_code": row.get("subject_code", ""),
                "internal_marks": rec.internal_marks,
                "assignment_marks": rec.assignment_marks,
                "test_marks": rec.test_marks,
                "total_marks": tot,
                "max_marks": rec.max_marks,
                "percentage": pct,
                "grade": grade,
                "category": category,
                "exam_date": rec.record_date,
                "recommendation": self._subject_recommendation(row["subject_name"], pct),
            }
            subjects_summary.append(item)
            if pct < self.weak_threshold:
                weak_subjects.append(item)
            elif pct >= self.strong_threshold:
                strong_subjects.append(item)

        overall_pct = round((total_obtained / total_max) * 100.0, 2) if total_max > 0 else 0.0
        avg_marks = (
            round(total_obtained / len(subjects_summary), 2) if subjects_summary else 0.0
        )

        # Polymorphic breakdown using Unit 8 AcademicAnalyzer subclasses
        polymorphic_analyzers: list[AcademicAnalyzer] = [
            InternalMarksAnalyzer(threshold=self.weak_threshold),
            AssignmentAnalyzer(threshold=self.weak_threshold),
            ExamMarksAnalyzer(threshold=self.weak_threshold),
        ]
        component_breakdown = [
            analyzer.analyze(self.marks_records) for analyzer in polymorphic_analyzers
        ]

        return {
            "subject_count": len(subjects_summary),
            "total_obtained": round(total_obtained, 2),
            "total_max": round(total_max, 2),
            "average_marks": avg_marks,
            "overall_percentage": overall_pct,
            "overall_grade": self.compute_grade(overall_pct) if subjects_summary else "N/A",
            "subjects": subjects_summary,
            "weak_subjects": weak_subjects,
            "strong_subjects": strong_subjects,
            "component_breakdown": component_breakdown,
        }

    @staticmethod
    def _subject_recommendation(subject_name: str, percentage: float) -> str:
        if percentage < 50:
            return (
                f"Critical: {subject_name} is below 50% ({percentage}%). "
                f"Increase weekly study hours by +3 hrs and focus on core concepts."
            )
        if percentage < 60:
            return (
                f"Needs Attention: {subject_name} is at {percentage}%. "
                f"Increase recommended weekly study hours for {subject_name} by +2 hrs."
            )
        if percentage >= 75:
            return (
                f"Strong Performance: {subject_name} is at {percentage}%. "
                f"Maintain current pace with weekly revision."
            )
        return (
            f"Steady Progress: {subject_name} is at {percentage}%. "
            f"Practice past test papers to cross 75%."
        )

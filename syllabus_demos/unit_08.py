"""
UNIT 8: Polymorphism and Data Abstraction.
Demonstrates Abstract Base Class (AcademicAnalyzer) with @abstractmethod analyze(),
overridden by InternalMarksAnalyzer, AssignmentAnalyzer, and ExamMarksAnalyzer.
"""
from modules.performance_analyzer import (
    AcademicAnalyzer,
    AssignmentAnalyzer,
    ExamMarksAnalyzer,
    InternalMarksAnalyzer,
)


def run_demo(custom_input: dict | None = None) -> dict:
    sample_records = [
        {"subject_name": "Mathematics", "internal_marks": 13, "assignment_marks": 10, "test_marks": 21},
        {"subject_name": "Python Programming", "internal_marks": 27, "assignment_marks": 18, "test_marks": 43},
        {"subject_name": "Database Management Systems", "internal_marks": 23, "assignment_marks": 16, "test_marks": 37},
        {"subject_name": "Physics", "internal_marks": 17, "assignment_marks": 12, "test_marks": 29},
    ]

    analyzers: list[AcademicAnalyzer] = [
        InternalMarksAnalyzer(max_internal=30.0),
        AssignmentAnalyzer(max_assignment=20.0),
        ExamMarksAnalyzer(max_exam=50.0),
    ]

    # Polymorphic dispatch: calling .analyze() uniformly on each subclass instance
    polymorphic_results = [analyzer.analyze(sample_records) for analyzer in analyzers]

    # Verify ABC cannot be instantiated directly
    try:
        AcademicAnalyzer("Abstract")  # type: ignore[abstract]
        abc_error = "Unexpectedly instantiated"
    except TypeError as exc:
        abc_error = f"TypeError as expected: {exc}"

    return {
        "unit_number": 8,
        "title": "Polymorphism and Data Abstraction",
        "concepts": [
            "Abstract Base Class (abc.ABC & @abstractmethod)",
            "Method Overriding in concrete subclasses",
            "Runtime Polymorphism via unified .analyze(records) loop",
        ],
        "explanation": (
            "AcademicAnalyzer is an Abstract Base Class defining the contract analyze(records). "
            "InternalMarksAnalyzer, AssignmentAnalyzer, and ExamMarksAnalyzer each override analyze() "
            "with different scoring denominators, and are invoked polymorphically in a single loop."
        ),
        "used_in": "modules/performance_analyzer.py",
        "source_file": "modules/performance_analyzer.py",
        "line_explanations": [
            {"lines": "class AcademicAnalyzer(ABC): @abstractmethod def analyze(...)", "meaning": "Prevents direct instantiation and forces subclasses to implement analyze()."},
            {"lines": "for analyzer in analyzers: analyzer.analyze(sample_records)", "meaning": "Polymorphic call executes the specific subclass implementation at runtime."},
        ],
        "sample_input": {"records_count": len(sample_records), "analyzers": [a.category_name for a in analyzers]},
        "expected_output": "Different analysis outputs from one polymorphic loop + TypeError when instantiating ABC.",
        "actual_output": {
            "abc_instantiation_guard": abc_error,
            "polymorphic_results": polymorphic_results,
        },
        "success": True,
    }

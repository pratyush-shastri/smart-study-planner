"""
UNIT 1: Tuple, Dictionary, Set, and Functions.
Demonstrates tuple indexing for subject records, dictionary mapping for marks,
set operations (union, intersection, difference) on assignments, and pure functions.
"""


def calculate_academic_statistics(subject_marks: dict[str, float]) -> dict[str, float | str]:
    """Calculate total, average, best subject, and weakest subject from a marks dictionary."""
    if not subject_marks:
        return {"total": 0.0, "average": 0.0, "highest_subject": "N/A", "lowest_subject": "N/A"}
    total = round(sum(subject_marks.values()), 2)
    average = round(total / len(subject_marks), 2)
    highest_subj = max(subject_marks, key=subject_marks.get)
    lowest_subj = min(subject_marks, key=subject_marks.get)
    return {
        "total": total,
        "average": average,
        "highest_subject": f"{highest_subj} ({subject_marks[highest_subj]}%)",
        "lowest_subject": f"{lowest_subj} ({subject_marks[lowest_subj]}%)",
    }


def run_demo(custom_input: dict | None = None) -> dict:
    # 1. Tuple operations for immutable subject records: (code, name, credits)
    subject_tuples = [
        ("MA301", "Mathematics", 4),
        ("CS302", "Python Programming", 4),
        ("CS303", "Database Management Systems", 4),
        ("PH301", "Physics", 3),
        ("ME304", "Engineering Mechanics", 3),
    ]
    first_subject_code = subject_tuples[0][0]
    first_subject_name = subject_tuples[0][1]
    total_credits = sum(rec[2] for rec in subject_tuples)

    # 2. Dictionary for subject-wise marks
    marks_dict = (
        custom_input.get("subject_marks")
        if custom_input and "subject_marks" in custom_input
        else {
            "Mathematics": 44.0,
            "Python Programming": 88.0,
            "Database Management Systems": 76.0,
            "Physics": 58.0,
            "Engineering Mechanics": 64.0,
        }
    )
    stats = calculate_academic_statistics(marks_dict)

    # 3. Set operations for completed & pending assignments
    completed_assignments = {"NumPy Lab 4", "Truss Assignment 2", "Python Setup"}
    assigned_tasks = {"NumPy Lab 4", "Truss Assignment 2", "Linear Algebra Set", "DBMS ER Diagram", "Physics Lab"}
    urgent_tasks = {"Linear Algebra Set", "DBMS ER Diagram"}

    all_tasks_union = sorted(completed_assignments | assigned_tasks)
    completed_from_assigned_intersection = sorted(completed_assignments & assigned_tasks)
    pending_difference = sorted(assigned_tasks - completed_assignments)
    pending_urgent_intersection = sorted((assigned_tasks - completed_assignments) & urgent_tasks)

    return {
        "unit_number": 1,
        "title": "Tuple, Dictionary, Set and Functions",
        "concepts": [
            "Tuple indexing & immutable records",
            "Dictionary key-value lookup & aggregation",
            "Set Union (|), Intersection (&), Difference (-)",
            "User-defined functions with parameters & return values",
        ],
        "explanation": (
            "Tuples store fixed subject metadata (code, name, credits); Dictionaries map each "
            "subject name to its marks; Sets compute completed vs pending assignments without duplicates; "
            "and Functions encapsulate reusable statistical calculations."
        ),
        "used_in": "modules/assignment_manager.py & modules/performance_analyzer.py",
        "source_file": "syllabus_demos/unit_01.py",
        "line_explanations": [
            {"lines": "subject_tuples[0][0], subject_tuples[0][1]", "meaning": "Tuple indexing accesses subject code and name from immutable records."},
            {"lines": "calculate_academic_statistics(marks_dict)", "meaning": "Function accepts a dictionary parameter and returns computed statistics."},
            {"lines": "completed_assignments | assigned_tasks", "meaning": "Set union combines all unique assignments."},
            {"lines": "assigned_tasks - completed_assignments", "meaning": "Set difference yields assignments still pending."},
        ],
        "sample_input": {
            "first_tuple": subject_tuples[0],
            "subject_marks": marks_dict,
            "completed_set": sorted(completed_assignments),
            "assigned_set": sorted(assigned_tasks),
        },
        "expected_output": "Computed average marks, total credits=18, and exact pending assignment difference.",
        "actual_output": {
            "tuple_indexing_demo": {
                "first_code": first_subject_code,
                "first_name": first_subject_name,
                "total_credits": total_credits,
            },
            "dictionary_statistics": stats,
            "set_operations": {
                "union_all_tasks": all_tasks_union,
                "intersection_completed_assigned": completed_from_assigned_intersection,
                "difference_pending_tasks": pending_difference,
                "urgent_pending_tasks": pending_urgent_intersection,
            },
        },
        "success": True,
    }

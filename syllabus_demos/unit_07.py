"""
UNIT 7: Inheritance.
Demonstrates single inheritance:
  Person (Parent) -> Student (Child)
  BaseRecord (Parent) -> AcademicRecord (Child)
Shows super().__init__(), inherited attributes/methods, and isinstance/issubclass checks.
"""
from models.student import AcademicRecord, BaseRecord, Person, Student


def run_demo(custom_input: dict | None = None) -> dict:
    name = (custom_input or {}).get("name", "Rahul Sharma")
    person = Person(name="Dr. Meera Iyer", email="meera.iyer@engcollege.edu")
    student = Student(
        name=name,
        roll_number="CS24B101",
        semester=3,
        branch="Computer Science & Engineering",
        email="rahul.sharma@engcollege.edu",
        daily_target_hours=4.0,
        student_id=101,
    )
    record = AcademicRecord(
        student_id=101,
        subject_name="Python Programming",
        internal_marks=27,
        assignment_marks=18,
        test_marks=43,
        max_marks=100,
    )

    return {
        "unit_number": 7,
        "title": "Inheritance",
        "concepts": [
            "Single Inheritance (Person -> Student, BaseRecord -> AcademicRecord)",
            "super().__init__() constructor chaining",
            "Inherited methods & attributes (summary_tag, to_dict)",
            "isinstance() and issubclass() verification",
        ],
        "explanation": (
            "Student inherits name and email from Person using super().__init__(), adding roll_number, "
            "semester, and branch. Similarly, AcademicRecord inherits student_id, record_date, and "
            "summary_tag() from BaseRecord."
        ),
        "used_in": "models/student.py",
        "source_file": "models/student.py",
        "line_explanations": [
            {"lines": "class Student(Person): super().__init__(name=name, email=email)", "meaning": "Reuses parent Person constructor before setting Student-specific fields."},
            {"lines": "class AcademicRecord(BaseRecord): super().__init__(...)", "meaning": "Inherits timestamped record metadata and summary_tag() helper."},
            {"lines": "def get_identity(self) -> str:", "meaning": "Student extends Person's get_identity() with roll number and semester."},
        ],
        "sample_input": {"student_name": name, "subject": "Python Programming", "marks": "27 + 18 + 43 / 100"},
        "expected_output": "Inherited attributes, super() chaining, and True for issubclass(Student, Person).",
        "actual_output": {
            "person_identity": person.get_identity(),
            "student_identity": student.get_identity(),
            "student_weekly_target_hours": student.calculate_weekly_target(),
            "academic_record_summary_tag": record.summary_tag(),
            "academic_record_computed": record.to_dict(),
            "inheritance_checks": {
                "issubclass(Student, Person)": issubclass(Student, Person),
                "isinstance(student, Person)": isinstance(student, Person),
                "issubclass(AcademicRecord, BaseRecord)": issubclass(AcademicRecord, BaseRecord),
                "isinstance(record, BaseRecord)": isinstance(record, BaseRecord),
            },
        },
        "success": True,
    }

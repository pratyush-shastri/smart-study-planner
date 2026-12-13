# Viva Preparation Guide &mdash; Smart Student Study Planner &amp; Performance Analyzer

Quick, clear answers for common faculty questions during your 3rd-semester **Advanced Python Programming (APP)** AAT evaluation.

---

### Q1. Why did you choose a Smart Student Study Planner and Performance Analyzer?
**Answer:** Students often track timetables, assignment deadlines, and marks in separate places and fail to notice weak subjects early. This project integrates all of them in a single Flask web app while practically demonstrating every unit (1&ndash;12) of the APP syllabus.

### Q2. Does this project use Machine Learning or AI?
**Answer:** No. It uses transparent **rule-based logic** and **mathematical analysis** (percentages, deficiency weighting, NumPy matrix normalization, and Pandas aggregations) implemented cleanly in Python.

### Q3. How are Tuples, Dictionaries, Sets, and Functions used? (Unit 1)
**Answer:**
- **Tuples** store fixed subject records `(code, name, credits)`.
- **Dictionaries** map subject names to marks for fast lookup and averages.
- **Sets** represent completed vs assigned tasks so we can compute union (`|`), intersection (`&`), and pending tasks via set difference (`-`).
- **Functions** encapsulate reusable statistics in `syllabus_demos/unit_01.py`.

### Q4. How does your CLI and Exception Handling work? (Unit 2)
**Answer:** `main.py` uses `argparse` for flags like `--student_id` and `--name`. Invalid marks, negative study hours, bad dates, and invalid CSV files raise custom exceptions defined in `modules/exceptions.py`. We demonstrate `try`, `except`, `else` (runs only on success), and `finally` (always runs cleanup).

### Q5. Explain your custom Iterator and Generators. (Unit 3)
**Answer:** In `modules/iterators_generators.py`:
- `StudySessionIterator` implements `__iter__()` and `__next__()` and raises `StopIteration` when exhausted.
- `weak_subjects_generator` and `daily_schedule_generator` use `yield` to produce weak subjects and daily timetable slots lazily without allocating full intermediate lists.

### Q6. What vectorized NumPy operations did you implement? (Units 4 &amp; 5)
**Answer:**
- In `modules/numpy_analysis.py` (Unit 4), a 2D `ndarray` (students &times; subjects) adds grace marks using broadcasting + `np.clip`, computes row/column stats (`axis=1`, `axis=0`), uses boolean indexing (`averages > 60`), and performs min-max normalization.
- In `modules/csv_analysis.py` (Unit 5), `csv.reader` loads `data/sample_marks.csv` into a 2D NumPy matrix to compute sum, mean, min, max, row sums, column sums, and matrix transpose (`.T`).

### Q7. How are OOP, Inheritance, and Polymorphism applied? (Units 6, 7 &amp; 8)
**Answer:**
- **Classes &amp; Constructors (Unit 6):** `Student`, `Subject`, `Assignment`, `StudySession`, and `PerformanceAnalyzer` validate inputs in `__init__`.
- **Inheritance (Unit 7):** `Student` inherits from `Person` (`super().__init__`) and `AcademicRecord` inherits from `BaseRecord`.
- **Abstraction &amp; Polymorphism (Unit 8):** `AcademicAnalyzer` is an Abstract Base Class (`abc.ABC`) with `@abstractmethod analyze()`. Subclasses `InternalMarksAnalyzer`, `AssignmentAnalyzer`, and `ExamMarksAnalyzer` override `analyze()` and are called polymorphically in one loop.

### Q8. How is Multithreading different from Producer-Consumer Concurrency in your project? (Units 9 &amp; 10)
**Answer:**
- **Unit 9 (`modules/threading_demo.py`):** Launches 3 independent worker threads (`DeadlineMonitorThread`, `PerformanceStatsThread`, `ReminderGeneratorThread`) synchronized with a `threading.Lock`.
- **Unit 10 (`modules/concurrency_demo.py`):** Demonstrates the **Producer-Consumer** pattern with a capacity-limited buffer and `threading.Condition`: the producer calls `condition.wait()` when the buffer is full, consumers wait when it is empty, and `condition.notify_all()` coordinates safe concurrent handoff.

### Q9. Why do you use both SQLite and MongoDB? (Units 11 &amp; 12)
**Answer:**
- **SQLite (`database/sqlite_db.py`)** is our primary relational database storing structured tables (`Students`, `Subjects`, `Marks`, `Assignments`, `StudySessions`) with foreign keys and parameterized SQL queries (`?`).
- **MongoDB (`database/mongodb_db.py`)** uses `pymongo` for schema-flexible JSON documents (`StudyActivityLogs`, `PerformanceHistory`, `Notifications`). If MongoDB is not running, the app honestly reports it as disconnected and continues operating seamlessly on SQLite.

### Q10. How did you verify the project?
**Answer:** Using `pytest` (`tests/test_student.py`, `test_performance.py`, `test_assignments.py`, `test_database.py`) covering calculations, exceptions, SQLite CRUD, Flask routes, CSV/PDF exports, and all 12 APP syllabus units &mdash; runnable directly from the terminal or inside **Faculty Presentation Mode**.

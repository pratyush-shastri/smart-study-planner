# Smart Student Study Planner and Performance Analyzer

**Course:** Advanced Python Programming (APP) &mdash; 3rd Semester Engineering Open-Ended Project (AAT)

A full-stack Python Flask academic productivity web application combining a real student study planner, assignment tracker, performance analyzer, report exporter (CSV/PDF/Matplotlib), and an interactive **Code Lab** demonstrating all 12 units of the Advanced Python Programming syllabus.

---

## Key Features

1. **Academic Overview Dashboard:** Live KPIs (subjects, study hours, completed/pending/overdue assignments, overall percentage, grade, average marks), Chart.js graphs, today's sessions, deadlines, and activity logs.
2. **Smart Study Planner:** Add subjects, schedule daily/weekly sessions, view 7-day calendar, edit/delete/complete sessions, and calculate rule-based weekly hours for weak subjects.
3. **Assignment Manager:** Add/edit/delete/complete assignments, assign priority (`Low`, `Medium`, `High`), filter overdue vs upcoming, and view approaching deadline warnings.
4. **Performance Analyzer:** Record internal, assignment, test, and maximum marks; compute percentages, grades, weak/strong subjects, and rule-based recommendations with Bar, Pie, and Component charts.
5. **Study Hours Tracker:** Track daily, weekly, and monthly study hours, adherence rate, and planned vs actual trends.
6. **Recommendations Engine:** Deterministic rule-based academic recommendations in Python.
7. **Reports (CSV & PDF):** Generate Academic, Weekly, Monthly, and Comparison reports using Pandas, Python `csv`, `FPDF2`, and `Matplotlib`.
8. **APP Syllabus Concepts (Code Lab):** Inspect real Python source code, line explanations, inputs, and execute all **12 APP Syllabus Units** live from the backend.
9. **Faculty Presentation Mode:** 11-section presentation view with architecture diagram, 12-unit syllabus mapping table, database status, and a live `pytest` runner.
10. **Demo Data Controls:** One-click **Load Demo Data** (Rahul Sharma, 5 subjects) and **Reset Demo Data**.

---

## Project Structure

```text
smart_study_planner/
├── app.py                  # Flask server & REST APIs
├── main.py                 # CLI interface (argparse + try/except/else/finally)
├── config.py               # App configuration (SQLite, MongoDB URI, paths)
├── requirements.txt        # Python dependencies
├── README.md               # Setup & documentation
├── VIVA_PREPARATION.md     # Faculty viva Q&A guide
├── database/
│   ├── schema.sql          # Relational SQLite schema
│   ├── sqlite_db.py        # Unit 11: Parameterized SQLite CRUD
│   └── mongodb_db.py       # Unit 12: PyMongo NoSQL CRUD + honest status check
├── models/
│   ├── student.py          # Units 6 & 7: Person -> Student, BaseRecord -> AcademicRecord
│   ├── subject.py          # Unit 6: Subject class
│   ├── assignment.py       # Unit 6: Assignment class
│   └── study_session.py    # Unit 6: StudySession class
├── modules/
│   ├── exceptions.py       # Unit 2: Custom exception hierarchy
│   ├── study_planner.py    # Timetable & weak-subject hour allocation
│   ├── assignment_manager.py # Deadlines & Unit 1 set operations
│   ├── performance_analyzer.py # Unit 8: AcademicAnalyzer ABC & subclasses
│   ├── recommendations.py  # Rule-based recommendation engine
│   ├── numpy_analysis.py   # Unit 4: 2D NumPy vectorized matrix ops
│   ├── csv_analysis.py     # Unit 5: CSV -> 2D NumPy array & transpose
│   ├── iterators_generators.py # Unit 3: Custom iterator & generators
│   ├── threading_demo.py   # Unit 9: 3 Python threads with Lock
│   ├── concurrency_demo.py # Unit 10: Producer-Consumer with Condition/Queue
│   ├── reports_generator.py # Pandas, CSV, FPDF2, Matplotlib
│   └── demo_data.py        # Load / Reset Rahul Sharma demo dataset
├── syllabus_demos/         # Unit 01..12 live demos for Code Lab
├── templates/              # Jinja2 HTML5 templates
├── static/                 # CSS3 & JS (Chart.js, theme toggle, API helpers)
├── data/                   # sample_marks.csv & study_planner.db
├── tests/                  # Pytest unit & integration tests
└── reports/                # Generated Matplotlib charts & exports
```

---

## Setup & Installation

### 1. Prerequisites
- Python 3.10+ (tested on Python 3.14)
- `pip`

### 2. Install Dependencies
```bash
cd smart_study_planner
pip install -r requirements.txt
```

### 3. Run the Web Application
```bash
python app.py
```
Open your browser and visit:
`http://127.0.0.1:5000`

### 4. Run the Command-Line Interface (Unit 2 Demo)
```bash
python main.py --student_id 101 --name "Rahul Sharma" --marks 44 88 76 58 64 --study_hours 4.5
```

### 5. Optional: Connect MongoDB (Unit 12)
SQLite is the primary working database so the app runs out-of-the-box without MongoDB.
To enable live MongoDB NoSQL logging (`StudyActivityLogs`, `PerformanceHistory`, `Notifications`):
1. Start local MongoDB (`mongod` on `mongodb://localhost:27017`) or use a MongoDB Atlas URI.
2. Either set the environment variable before launching Flask:
   - Windows PowerShell: `$env:MONGODB_URI="mongodb://localhost:27017"`
   - Linux/macOS: `export MONGODB_URI="mongodb://localhost:27017"`
3. Or paste the URI directly inside **APP Syllabus Concepts -> Unit 12** and click **Run Demo**.

### 6. Run Automated Tests (Pytest)
```bash
python -m pytest tests -v
```

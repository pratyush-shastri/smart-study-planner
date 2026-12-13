"""
Reports Generator module.
Uses Pandas for tabular analysis, Python's csv module for CSV export,
FPDF2 for PDF academic/study reports, and Matplotlib for server-side chart images.
"""
import csv
import io
import os
from datetime import datetime
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from fpdf import FPDF
from fpdf.enums import XPos, YPos

from config import Config


class ReportsGenerator:
    """Generates Academic, Weekly Study, Monthly Productivity, and Comparison Reports."""

    def __init__(self, reports_dir: str | None = None):
        self.reports_dir = reports_dir or Config.REPORTS_DIR
        os.makedirs(self.reports_dir, exist_ok=True)

    def build_report_data(
        self,
        student: dict[str, Any],
        performance: dict[str, Any],
        assignments_info: dict[str, Any],
        study_stats: dict[str, Any],
    ) -> dict[str, Any]:
        """Use Pandas DataFrames to compute clean report tables and summaries."""
        subjects_list = performance.get("subjects", [])
        if subjects_list:
            df_marks = pd.DataFrame(subjects_list)
            comparison = (
                df_marks[
                    [
                        "subject_name",
                        "internal_marks",
                        "assignment_marks",
                        "test_marks",
                        "total_marks",
                        "max_marks",
                        "percentage",
                        "grade",
                        "category",
                    ]
                ]
                .sort_values(by="percentage", ascending=False)
                .to_dict(orient="records")
            )
            best_row = df_marks.loc[df_marks["percentage"].idxmax()].to_dict()
            worst_row = df_marks.loc[df_marks["percentage"].idxmin()].to_dict()
        else:
            comparison = []
            best_row = None
            worst_row = None

        return {
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "student": student,
            "academic_report": {
                "overall_percentage": performance.get("overall_percentage", 0.0),
                "overall_grade": performance.get("overall_grade", "N/A"),
                "average_marks": performance.get("average_marks", 0.0),
                "subject_count": performance.get("subject_count", 0),
                "weak_subjects": [w["subject_name"] for w in performance.get("weak_subjects", [])],
                "strong_subjects": [s["subject_name"] for s in performance.get("strong_subjects", [])],
                "best_subject": best_row["subject_name"] if best_row else "N/A",
                "lowest_subject": worst_row["subject_name"] if worst_row else "N/A",
            },
            "weekly_study_report": {
                "weekly_completed_hours": study_stats.get("weekly_hours", 0.0),
                "weekly_planned_hours": study_stats.get("weekly_planned_hours", 0.0),
                "daily_hours_today": study_stats.get("daily_hours", 0.0),
                "adherence_percentage": study_stats.get("adherence_percentage", 0.0),
                "by_subject": study_stats.get("by_subject", []),
            },
            "monthly_productivity_report": {
                "monthly_completed_hours": study_stats.get("monthly_hours", 0.0),
                "total_completed_hours": study_stats.get("total_completed_hours", 0.0),
                "completed_assignments": assignments_info.get("completed_count", 0),
                "pending_assignments": assignments_info.get("pending_count", 0),
                "overdue_assignments": assignments_info.get("overdue_count", 0),
            },
            "subject_comparison": comparison,
        }

    def export_csv(self, report_data: dict[str, Any]) -> str:
        """Generate CSV content as string using Python's csv module."""
        output = io.StringIO()
        writer = csv.writer(output)
        student = report_data["student"]
        acad = report_data["academic_report"]
        weekly = report_data["weekly_study_report"]
        monthly = report_data["monthly_productivity_report"]

        writer.writerow(["Smart Student Study Planner & Performance Report"])
        writer.writerow(["Generated At", report_data["generated_at"]])
        writer.writerow(["Student Name", student.get("name", ""), "Roll Number", student.get("roll_number", "")])
        writer.writerow(["Branch", student.get("branch", ""), "Semester", student.get("semester", "")])
        writer.writerow([])
        writer.writerow(["Overall Academic Summary"])
        writer.writerow(["Overall Percentage", f"{acad['overall_percentage']}%", "Grade", acad["overall_grade"]])
        writer.writerow(["Average Marks", acad["average_marks"], "Weak Subjects", ", ".join(acad["weak_subjects"]) or "None"])
        writer.writerow([])
        writer.writerow(["Study & Productivity Summary"])
        writer.writerow(["Weekly Completed Hours", weekly["weekly_completed_hours"], "Weekly Planned Hours", weekly["weekly_planned_hours"]])
        writer.writerow(["Monthly Completed Hours", monthly["monthly_completed_hours"], "Adherence %", f"{weekly['adherence_percentage']}%"])
        writer.writerow(["Completed Assignments", monthly["completed_assignments"], "Pending Assignments", monthly["pending_assignments"]])
        writer.writerow([])
        writer.writerow([
            "Subject",
            "Internal Marks",
            "Assignment Marks",
            "Test Marks",
            "Total",
            "Max Marks",
            "Percentage",
            "Grade",
            "Category",
        ])
        for row in report_data["subject_comparison"]:
            writer.writerow([
                row["subject_name"],
                row["internal_marks"],
                row["assignment_marks"],
                row["test_marks"],
                row["total_marks"],
                row["max_marks"],
                f"{row['percentage']}%",
                row["grade"],
                row["category"],
            ])
        return output.getvalue()

    def export_pdf(self, report_data: dict[str, Any]) -> bytes:
        """Generate a clean academic & productivity PDF report using FPDF2."""
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        student = report_data["student"]
        acad = report_data["academic_report"]
        weekly = report_data["weekly_study_report"]
        monthly = report_data["monthly_productivity_report"]

        # Header
        pdf.set_fill_color(37, 99, 235)
        pdf.rect(0, 0, 210, 28, "F")
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(0, 10, "Smart Student Study Planner & Performance Report", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 6, f"Generated: {report_data['generated_at']} | Advanced Python Programming (APP)", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(10)

        # Student Details
        pdf.set_text_color(30, 41, 59)
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "1. Student Profile", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 6, f"Name: {student.get('name', 'N/A')}   |   Roll No: {student.get('roll_number', 'N/A')}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.cell(0, 6, f"Branch: {student.get('branch', 'N/A')}   |   Semester: {student.get('semester', 'N/A')}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(4)

        # Academic Summary
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "2. Academic Performance Summary", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 6, f"Overall Percentage: {acad['overall_percentage']}%   |   Grade: {acad['overall_grade']}   |   Average Marks: {acad['average_marks']}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.cell(0, 6, f"Strong Subjects: {', '.join(acad['strong_subjects']) or 'None'}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.cell(0, 6, f"Weak Subjects (<60%): {', '.join(acad['weak_subjects']) or 'None'}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(4)

        # Study Summary
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "3. Study Hours & Assignment Productivity", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 6, f"Weekly Study Hours: {weekly['weekly_completed_hours']}h / {weekly['weekly_planned_hours']}h planned (Adherence: {weekly['adherence_percentage']}%)", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.cell(0, 6, f"Monthly Completed Study Hours: {monthly['monthly_completed_hours']}h", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.cell(0, 6, f"Assignments -> Completed: {monthly['completed_assignments']} | Pending: {monthly['pending_assignments']} | Overdue: {monthly['overdue_assignments']}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(5)

        # Subject Comparison Table
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "4. Subject-Wise Comparison", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_fill_color(241, 245, 249)
        col_widths = [54, 20, 22, 18, 24, 22, 14, 18]
        headers = ["Subject", "Internal", "Assign.", "Test", "Total/Max", "Percent", "Grade", "Status"]
        for w, h in zip(col_widths, headers):
            pdf.cell(w, 8, h, border=1, fill=True)
        pdf.ln()

        pdf.set_font("Helvetica", "", 9)
        for row in report_data["subject_comparison"]:
            vals = [
                str(row["subject_name"])[:28],
                str(row["internal_marks"]),
                str(row["assignment_marks"]),
                str(row["test_marks"]),
                f"{row['total_marks']}/{row['max_marks']}",
                f"{row['percentage']}%",
                str(row["grade"]),
                str(row["category"]),
            ]
            for w, v in zip(col_widths, vals):
                pdf.cell(w, 7, v, border=1)
            pdf.ln()

        return bytes(pdf.output())

    def generate_matplotlib_chart(
        self, student_id: int, subjects_summary: list[dict[str, Any]]
    ) -> str:
        """Render a subject-wise performance bar chart via Matplotlib and save to reports/."""
        filename = f"performance_chart_student_{student_id}.png"
        out_path = os.path.join(self.reports_dir, filename)

        fig, ax = plt.subplots(figsize=(8, 4.2), dpi=130)
        if subjects_summary:
            names = [s["subject_name"][:18] for s in subjects_summary]
            pcts = [s["percentage"] for s in subjects_summary]
            colors = [
                "#ef4444" if p < 60 else ("#7c3aed" if p >= 75 else "#2563eb")
                for p in pcts
            ]
            bars = ax.bar(names, pcts, color=colors, width=0.52, edgecolor="none")
            ax.axhline(60, color="#f59e0b", linestyle="--", linewidth=1.2, label="Target Threshold (60%)")
            for bar, p in zip(bars, pcts):
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + 1.8,
                    f"{p:.1f}%",
                    ha="center",
                    va="bottom",
                    fontsize=9,
                    fontweight="bold",
                )
            ax.set_ylim(0, 110)
            ax.set_ylabel("Percentage (%)")
            ax.set_title("Subject-Wise Academic Performance (Matplotlib)")
            ax.legend(loc="upper right")
            plt.xticks(rotation=15, ha="right", fontsize=8.5)
        else:
            ax.text(0.5, 0.5, "No marks available yet", ha="center", va="center", fontsize=12)
            ax.axis("off")

        plt.tight_layout()
        fig.savefig(out_path)
        plt.close(fig)
        return out_path

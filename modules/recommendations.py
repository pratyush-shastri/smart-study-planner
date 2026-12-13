"""
Rule-based Personalized Recommendations Engine.
Generates transparent, deterministic recommendations from marks, assignments,
and study hours without claiming false AI/ML.
"""
from datetime import date, datetime
from typing import Any


class RecommendationEngine:
    """Produces prioritized, rule-based study and assignment recommendations."""

    def __init__(
        self,
        performance_summary: dict[str, Any],
        assignment_summary: dict[str, Any],
        study_stats: dict[str, Any],
        reference_date: date | None = None,
    ):
        self.performance = performance_summary
        self.assignments = assignment_summary
        self.study_stats = study_stats
        self.reference_date = reference_date or date.today()

    def generate(self) -> list[dict[str, str]]:
        recs: list[dict[str, str]] = []

        # 1. Subject-wise performance rules
        for subj in self.performance.get("subjects", []):
            name = subj["subject_name"]
            pct = subj["percentage"]
            if pct < 50.0:
                recs.append(
                    {
                        "category": "Academic Alert",
                        "severity": "high",
                        "title": f"{name} needs immediate attention ({pct}%)",
                        "detail": (
                            f"Your score in {name} is below 50%. Increase weekly study hours for "
                            f"{name} by 3 hours and review foundational chapters."
                        ),
                        "rule": "percentage < 50%",
                    }
                )
            elif pct < 60.0:
                recs.append(
                    {
                        "category": "Weak Subject",
                        "severity": "medium",
                        "title": f"{name} needs more attention ({pct}%)",
                        "detail": (
                            f"{name} is below the 60% target threshold. Schedule 2 extra practice "
                            f"sessions this week."
                        ),
                        "rule": "50% <= percentage < 60%",
                    }
                )
            elif pct >= 80.0:
                recs.append(
                    {
                        "category": "Strength",
                        "severity": "positive",
                        "title": f"Strong performance in {name} ({pct}%)",
                        "detail": (
                            f"You are excelling in {name} with grade {subj['grade']}. "
                            f"Maintain 2-3 hours/week of light revision."
                        ),
                        "rule": "percentage >= 80%",
                    }
                )

        # 2. Pending & approaching assignment rules
        pending_count = self.assignments.get("pending_count", 0)
        overdue_count = self.assignments.get("overdue_count", 0)
        if overdue_count > 0:
            recs.append(
                {
                    "category": "Deadline Alert",
                    "severity": "high",
                    "title": f"You have {overdue_count} overdue assignment(s)",
                    "detail": "Complete overdue submissions immediately to avoid internal mark penalties.",
                    "rule": "overdue_count > 0",
                }
            )
        if pending_count > 0:
            recs.append(
                {
                    "category": "Workload",
                    "severity": "medium" if pending_count >= 3 else "info",
                    "title": f"You have {pending_count} pending assignment(s)",
                    "detail": "Break pending assignments into 45-minute focused study blocks before their deadlines.",
                    "rule": "pending_count > 0",
                }
            )
        for item in self.assignments.get("upcoming", []):
            due = datetime.strptime(item["due_date"], "%Y-%m-%d").date()
            days_left = (due - self.reference_date).days
            if 0 <= days_left <= 3:
                recs.append(
                    {
                        "category": "Upcoming Deadline",
                        "severity": "high",
                        "title": f"Complete '{item['title']}' before its deadline",
                        "detail": f"Due in {days_left} day(s) on {item['due_date']} ({item.get('subject_name', '')}).",
                        "rule": "0 <= days_remaining <= 3",
                    }
                )

        # 3. Study consistency & adherence rules
        adherence = self.study_stats.get("adherence_percentage", 0.0)
        weekly_hours = self.study_stats.get("weekly_hours", 0.0)
        weekly_target = self.study_stats.get("daily_target", 4.0) * 7.0

        if weekly_hours < weekly_target * 0.6:
            recs.append(
                {
                    "category": "Study Consistency",
                    "severity": "medium",
                    "title": "Your weekly study hours are below target",
                    "detail": (
                        f"You completed {weekly_hours}h this week out of {weekly_target:.1f}h target. "
                        f"Add one 1.5h evening study slot per day."
                    ),
                    "rule": "weekly_hours < 60% of weekly_target",
                }
            )
        elif adherence >= 75.0:
            recs.append(
                {
                    "category": "Productivity",
                    "severity": "positive",
                    "title": f"Great study adherence ({adherence}%)",
                    "detail": "You are completing most of your planned study sessions consistently.",
                    "rule": "adherence >= 75%",
                }
            )

        if not recs:
            recs.append(
                {
                    "category": "Getting Started",
                    "severity": "info",
                    "title": "Add subjects, marks, and study sessions",
                    "detail": "Once data is recorded, personalized academic recommendations will appear here.",
                    "rule": "default",
                }
            )
        return recs

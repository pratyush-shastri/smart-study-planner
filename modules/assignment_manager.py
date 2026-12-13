"""
Assignment Manager module handling filtering, deadline warnings,
and Unit 1 Set operations on completed vs pending assignments.
"""
from datetime import date, datetime
from typing import Any


class AssignmentManager:
    """Analyzes assignment lists for overdue, upcoming, and set statistics."""

    def __init__(self, assignments: list[dict[str, Any]], reference_date: date | None = None):
        self.assignments = assignments
        self.reference_date = reference_date or date.today()

    def enrich(self) -> dict[str, Any]:
        enriched = []
        overdue = []
        upcoming = []
        approaching_warnings = []
        completed_set: set[str] = set()
        pending_set: set[str] = set()

        for a in self.assignments:
            due = datetime.strptime(a["due_date"], "%Y-%m-%d").date()
            days_rem = (due - self.reference_date).days
            is_overdue = a["status"] == "Pending" and days_rem < 0
            is_approaching = a["status"] == "Pending" and 0 <= days_rem <= 3

            item = dict(a)
            item["days_remaining"] = days_rem
            item["is_overdue"] = is_overdue
            item["is_approaching"] = is_approaching
            enriched.append(item)

            if a["status"] == "Completed":
                completed_set.add(a["title"])
            else:
                pending_set.add(a["title"])
                if is_overdue:
                    overdue.append(item)
                else:
                    upcoming.append(item)
                if is_approaching:
                    approaching_warnings.append(
                        f"'{a['title']}' ({a.get('subject_name', '')}) is due in {days_rem} day(s)!"
                    )

        return {
            "all": enriched,
            "overdue": overdue,
            "upcoming": upcoming,
            "approaching_warnings": approaching_warnings,
            "completed_count": len(completed_set),
            "pending_count": len(pending_set),
            "overdue_count": len(overdue),
            "set_summary": {
                "completed_titles": sorted(completed_set),
                "pending_titles": sorted(pending_set),
                "all_unique_union": sorted(completed_set | pending_set),
                "overlap_intersection": sorted(completed_set & pending_set),
                "remaining_difference": sorted(pending_set - completed_set),
            },
        }

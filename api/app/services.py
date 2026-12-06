"""Pure business logic (no database), so it is easy to unit test."""
from datetime import datetime

from .models import ReportStatus

S = ReportStatus

ALLOWED_TRANSITIONS: dict[ReportStatus, set[ReportStatus]] = {
    S.SUBMITTED: {S.UNDER_REVIEW, S.DISMISSED},
    S.UNDER_REVIEW: {S.INVESTIGATING, S.DISMISSED},
    S.INVESTIGATING: {S.RESOLVED, S.DISMISSED},
    S.RESOLVED: set(),
    S.DISMISSED: set(),
}

CLOSED_STATUSES = {S.RESOLVED, S.DISMISSED}


def can_transition(current: ReportStatus, new: ReportStatus) -> bool:
    return new in ALLOWED_TRANSITIONS[current]


def average_resolution_days(pairs: list[tuple[datetime, datetime]]) -> float | None:
    """Mean days between created and resolved. None when nothing is resolved."""
    if not pairs:
        return None
    total = sum((resolved - created).total_seconds() for created, resolved in pairs)
    return round(total / len(pairs) / 86400, 1)

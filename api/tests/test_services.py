from datetime import datetime, timedelta, timezone

from app.models import ReportStatus as S
from app.services import average_resolution_days, can_transition


def test_valid_transitions():
    assert can_transition(S.SUBMITTED, S.UNDER_REVIEW)
    assert can_transition(S.UNDER_REVIEW, S.INVESTIGATING)
    assert can_transition(S.INVESTIGATING, S.RESOLVED)
    assert can_transition(S.SUBMITTED, S.DISMISSED)


def test_invalid_transitions():
    assert not can_transition(S.SUBMITTED, S.RESOLVED)      # cannot skip review
    assert not can_transition(S.RESOLVED, S.INVESTIGATING)  # closed is final
    assert not can_transition(S.DISMISSED, S.UNDER_REVIEW)
    assert not can_transition(S.SUBMITTED, S.SUBMITTED)


def test_average_resolution_days():
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    pairs = [(t, t + timedelta(days=4)), (t, t + timedelta(days=10))]
    assert average_resolution_days(pairs) == 7.0


def test_average_resolution_days_empty():
    assert average_resolution_days([]) is None

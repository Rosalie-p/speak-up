from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Report, ReportStatus
from ..services import average_resolution_days

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("")
def public_stats(db: Session = Depends(get_db)):
    reports = db.scalars(select(Report)).all()
    by_status = {s.value: 0 for s in ReportStatus}
    by_category: dict[str, int] = {}
    for r in reports:
        by_status[r.status.value] += 1
        by_category[r.category.value] = by_category.get(r.category.value, 0) + 1

    def _aware(dt):  # SQLite drops tzinfo; harmless difference of two naive values
        return dt

    pairs = [
        (_aware(r.created_at), _aware(r.resolved_at))
        for r in reports
        if r.status == ReportStatus.RESOLVED and r.resolved_at
    ]
    closed = by_status["RESOLVED"] + by_status["DISMISSED"]
    return {
        "total": len(reports),
        "by_status": by_status,
        "by_category": by_category,
        "average_days_to_resolve": average_resolution_days(pairs),
        "resolution_rate": round(by_status["RESOLVED"] / len(reports), 2) if reports else 0,
        "closed": closed,
    }

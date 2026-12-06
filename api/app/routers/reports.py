from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_optional_user, require_roles
from ..models import Category, Report, ReportStatus, Role, StatusHistory, User, utcnow
from ..schemas import OfficerReportOut, PublicReportOut, ReportIn, StatusUpdateIn
from ..services import can_transition
from ..utils import generate_tracking_code

router = APIRouter(prefix="/reports", tags=["reports"])
staff = require_roles(Role.officer, Role.admin)


@router.post("", response_model=PublicReportOut, status_code=201)
def submit_report(
    data: ReportIn, db: Session = Depends(get_db), user: User | None = Depends(get_optional_user)
):
    """Anyone may submit. The reporter is only stored when logged in AND not anonymous."""
    reporter_id = user.id if (user and not data.anonymous) else None
    for _ in range(5):  # retry on the (very unlikely) code collision
        report = Report(
            tracking_code=generate_tracking_code(),
            title=data.title, description=data.description, category=data.category,
            county=data.county, anonymous=data.anonymous or user is None,
            status=ReportStatus.SUBMITTED, reporter_id=reporter_id,
        )
        db.add(report)
        db.flush()
        db.add(StatusHistory(report_id=report.id, from_status=None, to_status=ReportStatus.SUBMITTED))
        try:
            db.commit()
            db.refresh(report)
            return report
        except IntegrityError:
            db.rollback()
    raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Could not create report")


@router.get("/track/{code}", response_model=PublicReportOut)
def track(code: str, db: Session = Depends(get_db)):
    report = db.scalar(select(Report).where(Report.tracking_code == code.strip().upper()))
    if report is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No report with that tracking code")
    return report


@router.get("/mine", response_model=list[PublicReportOut])
def my_reports(db: Session = Depends(get_db), user: User | None = Depends(get_optional_user)):
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated")
    stmt = select(Report).where(Report.reporter_id == user.id).order_by(Report.created_at.desc())
    return db.scalars(stmt).all()


@router.get("", response_model=list[OfficerReportOut])
def queue(
    status_filter: ReportStatus | None = Query(default=None, alias="status"),
    category: Category | None = None,
    county: str | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(staff),
):
    stmt = select(Report).order_by(Report.created_at.asc())
    if status_filter:
        stmt = stmt.where(Report.status == status_filter)
    if category:
        stmt = stmt.where(Report.category == category)
    if county:
        stmt = stmt.where(Report.county.ilike(county))
    return db.scalars(stmt).all()


@router.patch("/{report_id}/status", response_model=OfficerReportOut)
def update_status(
    report_id: int, data: StatusUpdateIn, db: Session = Depends(get_db), user: User = Depends(staff)
):
    report = db.get(Report, report_id)
    if report is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Report not found")
    if not can_transition(report.status, data.status):
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"Cannot move a report from {report.status.value} to {data.status.value}",
        )
    db.add(StatusHistory(
        report_id=report.id, from_status=report.status, to_status=data.status,
        note=data.note, changed_by=user.id,
    ))
    report.status = data.status
    if data.status == ReportStatus.RESOLVED:
        report.resolved_at = utcnow()
    db.commit()
    db.refresh(report)
    return report

from datetime import timedelta

from .database import SessionLocal
from .models import Category, Report, ReportStatus, Role, StatusHistory, User, utcnow
from .security import hash_password
from .utils import generate_tracking_code


def main() -> None:
    db = SessionLocal()
    try:
        if db.query(User).count() > 0:
            print("Database already seeded, nothing to do.")
            return

        admin = User(email="admin@speakup.test", name="Site Admin",
                     password_hash=hash_password("Admin123!"), role=Role.admin)
        officer = User(email="officer@speakup.test", name="Case Officer",
                       password_hash=hash_password("Officer123!"), role=Role.officer)
        citizen = User(email="citizen@speakup.test", name="Test Citizen",
                       password_hash=hash_password("Citizen123!"), role=Role.citizen)
        db.add_all([admin, officer, citizen])
        db.flush()

        now = utcnow()
        samples = [
            ("Bribe demanded for a permit", "An official asked for cash to process a business permit.",
             Category.CORRUPTION, "Nairobi", ReportStatus.RESOLVED, 12, 4),
            ("Clinic staff turning patients away", "Patients are sent away without being seen.",
             Category.POOR_SERVICE, "Kisumu", ReportStatus.INVESTIGATING, 9, None),
            ("Excessive force at a roadblock", "A driver was threatened and struck at a checkpoint.",
             Category.POLICE_CONDUCT, "Mombasa", ReportStatus.UNDER_REVIEW, 6, None),
            ("Tender awarded without a process", "A road contract appears to have been awarded privately.",
             Category.CORRUPTION, "Nakuru", ReportStatus.SUBMITTED, 3, None),
            ("Land office delays for payments", "Staff delay title searches unless paid extra.",
             Category.ABUSE_OF_POWER, "Nairobi", ReportStatus.RESOLVED, 20, 10),
            ("Duplicate complaint", "Same issue as another open report.",
             Category.OTHER, "Eldoret", ReportStatus.DISMISSED, 15, 2),
        ]

        for title, desc, cat, county, status, age_days, days_to_resolve in samples:
            created = now - timedelta(days=age_days)
            resolved_at = (created + timedelta(days=days_to_resolve)) if (
                days_to_resolve and status == ReportStatus.RESOLVED) else None
            report = Report(
                tracking_code=generate_tracking_code(), title=title, description=desc,
                category=cat, county=county, anonymous=True, status=status,
                created_at=created, updated_at=created, resolved_at=resolved_at,
            )
            db.add(report)
            db.flush()
            db.add(StatusHistory(report_id=report.id, from_status=None,
                                 to_status=ReportStatus.SUBMITTED, changed_at=created))
            if status != ReportStatus.SUBMITTED:
                db.add(StatusHistory(report_id=report.id, from_status=ReportStatus.SUBMITTED,
                                     to_status=status, changed_by=officer.id,
                                     changed_at=resolved_at or created + timedelta(days=1)))

        db.commit()
        print("Seeded 3 users and 6 reports.")
        for r in db.query(Report).all():
            print(f"  {r.tracking_code}  {r.status.value:<13} {r.title}")
    finally:
        db.close()


if __name__ == "__main__":
    main()

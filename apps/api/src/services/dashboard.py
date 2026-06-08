from sqlalchemy.orm import Session

from domain.auth import CurrentUser
from domain.attendance.schemas import AttendanceSummary
from services.attendance_service import make_attendance_service


class DashboardService:
    def get_summary(self, db: Session, current_user: CurrentUser) -> AttendanceSummary:
        return make_attendance_service(db, current_user).get_summary()

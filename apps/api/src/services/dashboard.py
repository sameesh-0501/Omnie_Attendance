from domain.attendance.schemas import AttendanceSummary
from domain.attendance.service import AttendanceService


class DashboardService:
    def get_summary(self) -> AttendanceSummary:
        return AttendanceService().get_summary()

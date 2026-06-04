from domain.attendance import AttendanceService, AttendanceSummary


class DashboardService:
    def get_summary(self) -> AttendanceSummary:
        return AttendanceService().get_summary()

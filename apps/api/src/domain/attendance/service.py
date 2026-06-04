from datetime import datetime, timezone

from .schemas import AttendanceRecordRead, AttendanceSummary


class AttendanceService:
    def list_recent_records(self) -> list[AttendanceRecordRead]:
        return [
            AttendanceRecordRead(
                id="att-001",
                employee_id="emp-101",
                employee_name="Aarav Shah",
                check_in_at=datetime(2026, 6, 4, 8, 55, tzinfo=timezone.utc),
                check_out_at=datetime(2026, 6, 4, 17, 31, tzinfo=timezone.utc),
                status="present",
                shift_name="Morning",
            ),
            AttendanceRecordRead(
                id="att-002",
                employee_id="emp-102",
                employee_name="Meera Patel",
                check_in_at=datetime(2026, 6, 4, 9, 18, tzinfo=timezone.utc),
                check_out_at=None,
                status="late",
                shift_name="Morning",
            ),
        ]

    def get_summary(self) -> AttendanceSummary:
        return AttendanceSummary(
            present_today=124,
            late_check_ins=8,
            remote_staff=21,
            open_exceptions=4,
        )

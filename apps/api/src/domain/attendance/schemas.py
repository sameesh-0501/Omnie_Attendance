from datetime import datetime

from pydantic import BaseModel


class AttendanceRecordRead(BaseModel):
    id: str
    employee_id: str
    employee_name: str
    check_in_at: datetime
    check_out_at: datetime | None = None
    status: str
    shift_name: str


class AttendanceSummary(BaseModel):
    present_today: int
    late_check_ins: int
    remote_staff: int
    open_exceptions: int

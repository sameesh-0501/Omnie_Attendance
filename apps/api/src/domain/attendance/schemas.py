"""Attendance response schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class AttendanceRecordRead(BaseModel):
    id: str
    employee_id: str
    employee_name: str
    check_in_at: datetime
    check_out_at: datetime | None = None
    status: str
    shift_name: str

    class Config:
        from_attributes = True


class AttendanceSummary(BaseModel):
    present_today: int = 0
    late_check_ins: int = 0
    remote_staff: int = 0
    open_exceptions: int = 0
    recent_records: list[AttendanceRecordRead] = Field(default_factory=list)

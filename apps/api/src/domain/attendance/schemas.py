"""Attendance response and request schemas."""

from datetime import date, datetime

from pydantic import BaseModel, Field


class AttendanceRecordRead(BaseModel):
    id: int
    employee_id: int
    employee_name: str
    attendance_date: date
    check_in_at: datetime
    check_out_at: datetime | None = None
    work_mode: str
    check_in_source: str
    check_out_source: str | None = None
    status: str
    shift_name: str | None = None
    total_work_minutes: int | None = None
    late_minutes: int | None = None
    early_leave_minutes: int | None = None

    class Config:
        from_attributes = True


class AttendanceSummary(BaseModel):
    present_today: int = 0
    late_check_ins: int = 0
    remote_staff: int = 0
    open_exceptions: int = 0
    recent_records: list[AttendanceRecordRead] = Field(default_factory=list)


class AttendanceCheckInRequest(BaseModel):
    employee_id: int | None = None
    check_in_at: datetime | None = None
    work_mode: str = Field(default="office")
    check_in_source: str = Field(default="web")


class AttendanceCheckOutRequest(BaseModel):
    employee_id: int | None = None
    check_out_at: datetime | None = None
    check_out_source: str = Field(default="web")


class AttendanceStatusRead(BaseModel):
    employee_id: int
    attendance_date: date
    can_check_in: bool
    can_check_out: bool
    reason: str | None = None
    shift_name: str | None = None
    check_in_at: datetime | None = None
    check_out_at: datetime | None = None
    open_record_id: int | None = None


class AttendanceTodayRead(AttendanceRecordRead):
    can_check_in: bool = False
    can_check_out: bool = False
    reason: str | None = None


class AttendanceCalendarDayRead(BaseModel):
    attendance_date: date
    status: str
    check_in_at: datetime | None = None
    check_out_at: datetime | None = None
    is_holiday: bool = False
    is_week_off: bool = False
    has_shift: bool = False
    shift_name: str | None = None
    work_mode: str | None = None


class AttendanceListFilters(BaseModel):
    employee_id: int | None = None
    department_id: int | None = None
    status: str | None = None
    date_from: date | None = None
    date_to: date | None = None
    page: int = 1
    page_size: int = 20


class AttendanceRecordPage(BaseModel):
    items: list[AttendanceRecordRead]
    total: int
    page: int
    page_size: int

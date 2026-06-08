"""Attendance regularization schemas."""

from datetime import date, datetime

from pydantic import BaseModel, Field


class AttendanceRegularizationCreate(BaseModel):
    attendance_date: date
    requested_check_in_at: datetime | None = None
    requested_check_out_at: datetime | None = None
    reason: str = Field(min_length=1, max_length=500)


class AttendanceRegularizationReview(BaseModel):
    approve: bool
    review_comment: str | None = Field(default=None, max_length=500)


class AttendanceRegularizationCancel(BaseModel):
    cancellation_reason: str = Field(min_length=1, max_length=500)


class AttendanceRegularizationRead(BaseModel):
    id: int
    employee_id: int
    attendance_record_id: int | None = None
    attendance_date: date
    requested_check_in_at: datetime | None = None
    requested_check_out_at: datetime | None = None
    reason: str
    status: str
    reviewed_by: int | None = None
    reviewed_at: datetime | None = None
    review_comment: str | None = None
    cancellation_reason: str | None = None

    class Config:
        from_attributes = True


class AttendanceRegularizationListFilters(BaseModel):
    employee_id: int | None = None
    department_id: int | None = None
    status: str | None = None
    date_from: date | None = None
    date_to: date | None = None
    page: int = 1
    page_size: int = 20


class AttendanceRegularizationPage(BaseModel):
    items: list[AttendanceRegularizationRead]
    total: int
    page: int
    page_size: int

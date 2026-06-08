# app/domain/leave/schema.py
"""Leave request and response schemas."""
from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, field_validator

from domain.leave.model import LeaveStatus


class LeaveTypeCreate(BaseModel):
    name: str
    max_days_per_year: int
    is_paid: bool = True
    description: Optional[str] = None


class LeaveTypeResponse(BaseModel):
    id: int
    name: str
    max_days_per_year: int
    is_paid: bool
    description: Optional[str] = None

    class Config:
        from_attributes = True


class LeaveApplyRequest(BaseModel):
    leave_type_id: int
    start_date: date
    end_date: date
    reason: str

    @field_validator("end_date")
    @classmethod
    def validate_dates(cls, end_date, info):
        start_date = info.data.get("start_date")
        if start_date and end_date < start_date:
            raise ValueError("end_date must be greater than or equal to start_date")
        return end_date


class LeaveResponse(BaseModel):
    id: int
    employee_id: int
    leave_type: LeaveTypeResponse
    start_date: date
    end_date: date
    total_days: int
    reason: str
    status: LeaveStatus
    approved_by: Optional[int] = None
    rejection_reason: Optional[str] = None
    applied_at: datetime
    reviewed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class LeaveRejectRequest(BaseModel):
    rejection_reason: str


class LeaveSummaryItem(BaseModel):
    leave_type: str
    total_allowed: int
    taken: int
    left: int


class LeaveSummaryResponse(BaseModel):
    leave_summary: list[LeaveSummaryItem]

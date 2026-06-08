from datetime import date, time
from typing import Optional
from pydantic import BaseModel, field_validator


# ─── Week Off ───────────────────────────────────────────

class WeekOffCreate(BaseModel):
    day_of_week: int        # 0=Monday, 6=Sunday
    week_type: str          # all, 1st, 2nd, 3rd, 4th

    @field_validator("day_of_week")
    def validate_day(cls, v):
        if v not in range(7):
            raise ValueError("day_of_week must be 0-6")
        return v

    @field_validator("week_type")
    def validate_week_type(cls, v):
        if v not in ["all", "1st", "2nd", "3rd", "4th"]:
            raise ValueError("week_type must be all, 1st, 2nd, 3rd or 4th")
        return v


class WeekOffResponse(BaseModel):
    id: int
    shift_id: int
    day_of_week: int
    week_type: str

    model_config = {"from_attributes": True}

""" It allows Pydantic to create a response model directly from an object (such as a SQLAlchemy model).
Pydantic reads values using attributes like obj.id, obj.name, etc.
Without it, Pydantic expects data in dictionary form like {"id": 1, "name": "Morning"}."""

# ─── Shift ──────────────────────────────────────────────

class ShiftCreate(BaseModel):
    name: str
    start_time: time
    end_time: time
    is_night_shift: bool = False
    grace_minutes: int = 15
    half_day_hours: float = 4.5
    short_leave_hours: float = 2.0
    week_offs: list[WeekOffCreate] = []

    @field_validator("name")
    def validate_name(cls, v):
        if not v.strip():
            raise ValueError("Shift name cannot be empty")
        return v.strip()

    @field_validator("end_time")
    def validate_times(cls, v, info):
        start = info.data.get("start_time")
        is_night = info.data.get("is_night_shift", False)
        if start and not is_night and v <= start:
            raise ValueError("end_time must be after start_time for non-night shifts")
        return v


class ShiftResponse(BaseModel):
    id: int
    name: str
    start_time: time
    end_time: time
    is_night_shift: bool
    grace_minutes: int
    half_day_hours: float
    short_leave_hours: float
    is_active: bool
    week_offs: list[WeekOffResponse] = []

    model_config = {"from_attributes": True}
    # Pydantic can create this response directly from a SQLAlchemy object.

class ShiftUpdate(BaseModel):
    name: Optional[str] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    is_night_shift: Optional[bool] = None
    grace_minutes: Optional[int] = None
    half_day_hours: Optional[float] = None
    short_leave_hours: Optional[float] = None


# ─── Employee Shift ─────────────────────────────────────

class ShiftAssignRequest(BaseModel):
    employee_id: int
    shift_id: int
    effective_from: date
    reason: Optional[str] = None

    @field_validator("effective_from")
    def validate_date(cls, v):
        from datetime import date as d
        if v < d.today():
            raise ValueError("effective_from cannot be in the past")
        return v


class EmployeeShiftResponse(BaseModel):
    id: int
    employee_id: int
    shift_id: int
    department_id: int | None = None
    effective_from: date
    effective_to: Optional[date]
    reason: Optional[str]
    shift: ShiftResponse

    model_config = {"from_attributes": True}


class DepartmentShiftAssignRequest(BaseModel):
    department_id: int
    shift_id: int
    effective_from: date
    reason: Optional[str] = None

    @field_validator("effective_from")
    def validate_date(cls, v):
        from datetime import date as d
        if v < d.today():
            raise ValueError("effective_from cannot be in the past")
        return v


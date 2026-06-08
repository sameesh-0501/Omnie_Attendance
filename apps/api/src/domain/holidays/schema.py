from datetime import date
from typing import Optional
from pydantic import BaseModel, field_validator


# ─── Holiday ─────────────────────────────────────────────

class HolidayCreate(BaseModel):
    name: str
    date: date
    type: str  # national regional optional
    department_id: int | None = None

    @field_validator("type")
    def validate_type(cls, v):
        if v not in ["national", "regional", "optional"]:
            raise ValueError("type must be national, regional or optional")
        return v

    @field_validator("name")
    def validate_name(cls, v):
        if not v.strip():
            raise ValueError("Holiday name cannot be empty")
        return v.strip()


class HolidayUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    department_id: int | None = None

    @field_validator("type")
    def validate_type(cls, v):
        if v and v not in ["national", "regional", "optional"]:
            raise ValueError("type must be national, regional or optional")
        return v


class HolidayResponse(BaseModel):
    id: int
    name: str
    date: date
    type: str
    department_id: int | None = None
    is_active: bool
    created_by: int
    created_at: date

    model_config = {"from_attributes": True}



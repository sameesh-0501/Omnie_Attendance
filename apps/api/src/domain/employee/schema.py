# app/domain/employee/schema.py
"""Employee request and response schemas."""

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class EmployeeCreate(BaseModel):
    employee_code: str
    full_name: str
    email: str
    password: str
    department_id: Optional[int] = None
    manager_id: Optional[int] = None
    designation_id: Optional[int] = None
    date_of_joining: Optional[date] = None
    status: Optional[str] = "active"


class EmployeeUpdate(BaseModel):
    employee_code: Optional[str] = None
    full_name: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None
    department_id: Optional[int] = None
    manager_id: Optional[int] = None
    designation_id: Optional[int] = None
    date_of_joining: Optional[date] = None
    status: Optional[str] = None


class EmployeeResponse(BaseModel):
    id: int
    employee_code: str
    full_name: str
    email: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

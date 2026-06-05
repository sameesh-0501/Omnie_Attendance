from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class EmployeeManagerMappingCreate(BaseModel):
    employee_id: int
    manager_id: int
    effective_from: datetime
    effective_to: Optional[datetime] = None


class EmployeeManagerMappingUpdate(BaseModel):
    manager_id: Optional[int] = None
    effective_from: Optional[datetime] = None
    effective_to: Optional[datetime] = None


class EmployeeManagerMappingResponse(BaseModel):
    id: int
    employee_id: int
    manager_id: int
    effective_from: datetime
    effective_to: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class UserRoleCreate(BaseModel):
    employee_id: int
    role_id: int
    effective_from: Optional[datetime] = None
    effective_to: Optional[datetime] = None


class UserRoleResponse(BaseModel):
    id: int
    employee_id: int
    role_id: int
    effective_from: Optional[datetime]
    effective_to: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
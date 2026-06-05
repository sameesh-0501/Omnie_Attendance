"""Role Pydantic schemas."""

from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class RoleCreate(BaseModel):
    name: str
    description: Optional[str] = None
    is_active: Optional[bool] = True


class RoleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class RoleOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
"""Permission schemas."""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class PermissionCreate(BaseModel):
    name: str
    description: Optional[str] = None
    module: str


class PermissionUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    module: Optional[str] = None


class PermissionOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    module: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
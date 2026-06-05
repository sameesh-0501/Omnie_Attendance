# app/domain/designation/schema.py
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class DesignationCreate(BaseModel):
    name: str
    description: Optional[str] = None
    level: int


class DesignationUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    level: Optional[int] = None


class DesignationResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    level: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
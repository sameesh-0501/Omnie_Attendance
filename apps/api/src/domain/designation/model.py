# app/domain/designation/model.py
"""Designation database models."""

import datetime
from sqlalchemy import Column, DateTime, Integer, String
from db.base import Base

class Designation(Base):
    __tablename__ = "designations"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(100), nullable=True)
    level = Column(Integer, nullable=False)
    created_at = Column(
        DateTime,
        default=datetime.datetime.utcnow
    )
    updated_at = Column(
        DateTime,
        default=datetime.datetime.utcnow,
        onupdate=datetime.datetime.utcnow
    )
"""Employee Manager Mapping database model."""

import datetime
from sqlalchemy import Column, DateTime, Integer, ForeignKey
from sqlalchemy.orm import relationship
from db.base import Base


class EmployeeManagerMapping(Base):
    __tablename__ = "employee_manager_mapping"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(
        Integer,
        ForeignKey("employees.id"),
        nullable=False,
        index=True
    )

    manager_id = Column(
        Integer,
        ForeignKey("employees.id"),
        nullable=False,
        index=True
    )

    effective_from = Column(DateTime, nullable=False)

    effective_to = Column(DateTime, nullable=True)

    created_at = Column(
        DateTime,
        default=datetime.datetime.utcnow
    )

    updated_at = Column(
        DateTime,
        default=datetime.datetime.utcnow,
        onupdate=datetime.datetime.utcnow
    )
    employee = relationship("Employee", foreign_keys=[employee_id], lazy="selectin")
    manager = relationship("Employee", foreign_keys=[manager_id], lazy="selectin")

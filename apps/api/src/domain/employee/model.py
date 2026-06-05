# app/domain/employee/model.py
"""Employee database models."""

import datetime

from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from db.base import Base


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    employee_code = Column(String(50), unique=True, index=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    manager_id = Column(Integer, ForeignKey("employees.id"), nullable=True)
    #designation = Column(String)
    designation_id = Column(Integer, ForeignKey("designations.id"), nullable=True)
    date_of_joining = Column(Date)
    status = Column(String(50), default="active")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(
        DateTime,
        default=datetime.datetime.utcnow,
        onupdate=datetime.datetime.utcnow,
    )
    department = relationship("Department", foreign_keys=[department_id], lazy="selectin")
    designation = relationship("Designation", foreign_keys=[designation_id], lazy="selectin")
    manager = relationship(
        "Employee",
        remote_side=[id],
        foreign_keys=[manager_id],
        backref="subordinates",
        lazy="selectin",
    )
    user_roles = relationship(
        "UserRole",
        back_populates="employee",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    employee_shifts = relationship(
        "EmployeeShift",
        back_populates="employee",
        cascade="all, delete-orphan",
        lazy="selectin",
        foreign_keys="[EmployeeShift.employee_id]",
    )

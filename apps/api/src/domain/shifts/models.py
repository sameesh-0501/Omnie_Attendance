from datetime import date, time
import enum

from db.base import Base
from sqlalchemy import String, Time, Date, ForeignKey, Boolean, Integer, Float
from sqlalchemy.orm import relationship
from sqlalchemy.orm import Mapped, mapped_column

class Shift(Base):
    __tablename__ = "shifts"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    end_time: Mapped[time] = mapped_column(Time, nullable=False)
    is_night_shift: Mapped[bool] = mapped_column(nullable=False, default=False)
    grace_minutes: Mapped[int] = mapped_column(nullable=False, default=0)
    half_day_hours: Mapped[float] = mapped_column(Float, nullable=False, default=4.5)
    short_leave_hours: Mapped[float] = mapped_column(Float, nullable=False, default=2.0)
    is_active: Mapped[bool] = mapped_column(nullable=False, default=True)
    created_by: Mapped[int] = mapped_column(ForeignKey("employees.id"), nullable=False, index=True)
    created_at: Mapped[date] = mapped_column(Date, nullable=False)

    # relationships

    week_offs: Mapped[list["WeekOff"]] = relationship(
        "WeekOff", back_populates="shift", cascade="all, delete-orphan"
    )
    employee_shifts: Mapped[list["EmployeeShift"]] = relationship(
        "EmployeeShift", back_populates="shift"
    )
    attendance_records: Mapped[list["AttendanceRecord"]] = relationship(
        "AttendanceRecord", back_populates="shift"
    )

class WeekOff(Base):
    __tablename__ = "week_offs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    shift_id: Mapped[int] = mapped_column(ForeignKey("shifts.id"), nullable=False, index=True)
    day_of_week: Mapped[int] = mapped_column(nullable=False)  # 0=Monday, 6=Sunday
    week_type: Mapped[str] = mapped_column(String(20), nullable=False)  # e.g., "weekly", "biweekly"

    # relationships

    shift: Mapped["Shift"] = relationship("Shift", back_populates="week_offs")


class EmployeeShift(Base):
    __tablename__ = "employee_shifts"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"), nullable=False, index=True)
    shift_id: Mapped[int] = mapped_column(ForeignKey("shifts.id"), nullable=False, index=True)
    department_id: Mapped[int | None] = mapped_column(ForeignKey("departments.id"), nullable=True, index=True)
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    effective_to: Mapped[date | None] = mapped_column(Date, nullable=True)
    assigned_by: Mapped[int] = mapped_column(ForeignKey("employees.id"), nullable=False, index=True)
    reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[date] = mapped_column(Date, nullable=False)

    # relationships
    shift: Mapped["Shift"] = relationship("Shift", back_populates="employee_shifts", foreign_keys=[shift_id])
    employee: Mapped["Employee"] = relationship("Employee", back_populates="employee_shifts", foreign_keys=[employee_id])
    department: Mapped["Department"] = relationship("Department", foreign_keys=[department_id])


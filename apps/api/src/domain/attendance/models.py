"""Attendance database models."""

import datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.base import Base


class AttendanceRecord(Base):
    __tablename__ = "attendance_records"
    __table_args__ = (
        UniqueConstraint(
            "employee_id",
            "attendance_date",
            name="uq_attendance_records_employee_id_attendance_date",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.id"),
        nullable=False,
        index=True,
    )
    shift_id: Mapped[int | None] = mapped_column(
        ForeignKey("shifts.id"),
        nullable=True,
    )
    attendance_date: Mapped[datetime.date] = mapped_column(Date, nullable=False, index=True)
    check_in_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    check_out_at: Mapped[datetime.datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    work_mode: Mapped[str] = mapped_column(String(20), nullable=False, default="office")
    check_in_source: Mapped[str] = mapped_column(String(20), nullable=False, default="web")
    check_out_source: Mapped[str | None] = mapped_column(String(20), nullable=True)
    total_work_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    late_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    early_leave_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(30), nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.datetime.utcnow,
        nullable=False,
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.datetime.utcnow,
        onupdate=datetime.datetime.utcnow,
        nullable=False,
    )

    employee = relationship("Employee", lazy="selectin")
    shift = relationship("Shift", back_populates="attendance_records", lazy="selectin")
    regularizations = relationship(
        "AttendanceRegularization",
        back_populates="attendance_record",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

from datetime import date

from sqlalchemy import Boolean, Date, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.base import Base


class Holiday(Base):
    __tablename__ = "holidays"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    type: Mapped[str] = mapped_column(String(20), nullable=False)  # national regional optional
    department_id: Mapped[int | None] = mapped_column(ForeignKey("departments.id"), nullable=True, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_by: Mapped[int] = mapped_column(ForeignKey("employees.id"), nullable=False)
    created_at: Mapped[date] = mapped_column(Date, nullable=False)

    department: Mapped["Department"] = relationship("Department")


class HolidayEmployeeException(Base):
    __tablename__ = "holiday_employee_exceptions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    holiday_id: Mapped[int] = mapped_column(ForeignKey("holidays.id"), nullable=False, index=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"), nullable=False, index=True)
    reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[date] = mapped_column(Date, nullable=False)

    holiday: Mapped["Holiday"] = relationship("Holiday")
    employee: Mapped["Employee"] = relationship("Employee")

"""Attendance business service."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from math import floor
from typing import Iterable
from zoneinfo import ZoneInfo

from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from core.config import config
from domain.attendance import service as attendance_repo
from domain.attendance.models import AttendanceRecord
from domain.attendance.schemas import (
    AttendanceCalendarDayRead,
    AttendanceCheckInRequest,
    AttendanceCheckOutRequest,
    AttendanceRecordRead,
    AttendanceStatusRead,
    AttendanceSummary,
    AttendanceTodayRead,
)
from domain.auth import CurrentUser
from domain.department.model import Department
from domain.employee.model import Employee
from domain.employee_manager_mapping.model import EmployeeManagerMapping
from domain.holidays.models import Holiday, HolidayEmployeeException
from domain.shifts.models import EmployeeShift, Shift, WeekOff


ALLOWED_ATTENDANCE_SOURCES = {"web", "mobile", "kiosk", "manual"}
ALLOWED_WORK_MODES = {"office", "remote", "field"}


@dataclass(slots=True)
class AttendanceServiceError(Exception):
    error_code: str
    message: str
    status_code: int = 400


def _ensure_allowed(value: str, allowed: set[str], field_name: str) -> str:
    normalized = value.strip().lower()
    if normalized not in allowed:
        raise AttendanceServiceError(
            error_code=f"invalid_{field_name}",
            message=f"Invalid {field_name}.",
            status_code=422,
        )
    return normalized


class AttendanceService:
    def __init__(self, db: Session, current_user: CurrentUser) -> None:
        self.db = db
        self.current_user = current_user
        self.settings = config()
        self.timezone: ZoneInfo = self.settings.organization_timezone_info

    # ------------------------------------------------------------------
    # Generic helpers
    # ------------------------------------------------------------------

    def _now_utc(self) -> datetime:
        return datetime.now(UTC)

    def _to_local(self, value: datetime) -> datetime:
        if value.tzinfo is None:
            value = value.replace(tzinfo=UTC)
        return value.astimezone(self.timezone)

    def _to_utc(self, value: datetime) -> datetime:
        if value.tzinfo is None:
            value = value.replace(tzinfo=self.timezone)
        return value.astimezone(UTC)

    def _today_local(self, value: datetime | None = None) -> date:
        return self._to_local(value or self._now_utc()).date()

    def _current_employee(self) -> Employee:
        if not self.current_user.email:
            raise AttendanceServiceError(
                error_code="employee_not_linked",
                message="Valid token but no linked employee was found.",
                status_code=403,
            )

        employee = (
            self.db.query(Employee)
            .filter(
                Employee.email == self.current_user.email,
                Employee.status == "active",
            )
            .first()
        )
        if not employee:
            raise AttendanceServiceError(
                error_code="employee_not_linked",
                message="Valid token but no linked employee was found.",
                status_code=403,
            )
        return employee

    def _has_role(self, role: str) -> bool:
        return any(item.lower() == role for item in self.current_user.roles)

    def _is_admin_or_hr(self) -> bool:
        return self._has_role("admin") or self._has_role("hr")

    def _normalize_page(self, page: int | None, page_size: int | None) -> tuple[int, int]:
        normalized_page = max(page or 1, 1)
        normalized_page_size = page_size or self.settings.attendance_default_page_size
        normalized_page_size = max(1, min(normalized_page_size, self.settings.attendance_max_page_size))
        return normalized_page, normalized_page_size

    def _employee_scope_ids(self, attendance_date: date | None = None) -> list[int]:
        if self._is_admin_or_hr():
            return [
                employee.id
                for employee in self.db.query(Employee.id).filter(Employee.status == "active").all()
            ]

        current_employee = self._current_employee()
        visible_ids = {current_employee.id}

        direct_report_ids = {
            row.id
            for row in self.db.query(Employee.id)
            .filter(
                Employee.manager_id == current_employee.id,
                Employee.status == "active",
            )
            .all()
        }
        visible_ids.update(direct_report_ids)

        department_ids = {
            row.id
            for row in self.db.query(Department.id)
            .filter(Department.manager_id == current_employee.id)
            .all()
        }
        if department_ids:
            dept_employee_ids = {
                row.id
                for row in self.db.query(Employee.id)
                .filter(
                    Employee.department_id.in_(department_ids),
                    Employee.status == "active",
                )
                .all()
            }
            visible_ids.update(dept_employee_ids)

        mapping_query = self.db.query(EmployeeManagerMapping.employee_id).filter(
            EmployeeManagerMapping.manager_id == current_employee.id,
        )
        if attendance_date is not None:
            start_of_day = datetime.combine(attendance_date, datetime.min.time())
            end_of_day = datetime.combine(attendance_date, datetime.max.time())
            mapping_query = mapping_query.filter(
                EmployeeManagerMapping.effective_from <= start_of_day,
                or_(
                    EmployeeManagerMapping.effective_to.is_(None),
                    EmployeeManagerMapping.effective_to >= end_of_day,
                ),
            )
        else:
            now = datetime.utcnow()
            mapping_query = mapping_query.filter(
                EmployeeManagerMapping.effective_from <= now,
                or_(
                    EmployeeManagerMapping.effective_to.is_(None),
                    EmployeeManagerMapping.effective_to >= now,
                ),
            )
        visible_ids.update(row.employee_id for row in mapping_query.all())
        return sorted(visible_ids)

    def _resolve_target_employee(self, employee_id: int | None) -> Employee:
        if employee_id is not None:
            if not self._is_admin_or_hr():
                current_employee = self._current_employee()
                if employee_id != current_employee.id and employee_id not in self._employee_scope_ids():
                    raise AttendanceServiceError(
                        error_code="forbidden",
                        message="You do not have access to this employee.",
                        status_code=403,
                    )
            target = self.db.query(Employee).filter(Employee.id == employee_id).first()
            if not target or target.status != "active":
                raise AttendanceServiceError(
                    error_code="employee_not_found",
                    message="Employee not found.",
                    status_code=404,
                )
            return target

        return self._current_employee()

    def _get_shift_assignment(
        self,
        employee_id: int,
        attendance_date: date,
    ) -> EmployeeShift | None:
        return (
            self.db.query(EmployeeShift)
            .options(joinedload(EmployeeShift.shift))
            .filter(
                EmployeeShift.employee_id == employee_id,
                EmployeeShift.effective_from <= attendance_date,
                or_(
                    EmployeeShift.effective_to.is_(None),
                    EmployeeShift.effective_to >= attendance_date,
                ),
            )
            .order_by(EmployeeShift.effective_from.desc())
            .first()
        )

    def _holiday_for_date(self, attendance_date: date, employee_id: int) -> bool:
        holiday = (
            self.db.query(Holiday)
            .filter(
                Holiday.date == attendance_date,
                Holiday.is_active == True,  # noqa: E712
            )
            .first()
        )
        if not holiday:
            return False

        exception = (
            self.db.query(HolidayEmployeeException)
            .filter(
                HolidayEmployeeException.holiday_id == holiday.id,
                HolidayEmployeeException.employee_id == employee_id,
            )
            .first()
        )
        return exception is None

    def _week_off_for_date(self, shift: Shift, attendance_date: date) -> bool:
        week_offs = (
            self.db.query(WeekOff)
            .filter(WeekOff.shift_id == shift.id)
            .all()
        )
        if not week_offs:
            return False

        day_of_week = attendance_date.weekday()
        week_of_month = ((attendance_date.day - 1) // 7) + 1
        week_label = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th"}.get(week_of_month, "4th")
        for week_off in week_offs:
            if week_off.day_of_week != day_of_week:
                continue
            if week_off.week_type == "all":
                return True
            if week_off.week_type == week_label:
                return True
        return False

    def _shift_window(
        self,
        shift: Shift,
        attendance_date: date,
    ) -> tuple[datetime, datetime]:
        start_dt = datetime.combine(attendance_date, shift.start_time, tzinfo=self.timezone)
        end_dt = datetime.combine(attendance_date, shift.end_time, tzinfo=self.timezone)
        if shift.is_night_shift or end_dt <= start_dt:
            end_dt += timedelta(days=1)
        return start_dt, end_dt

    def _late_minutes(self, shift: Shift, check_in_at: datetime, attendance_date: date) -> int:
        start_dt, _end_dt = self._shift_window(shift, attendance_date)
        allowed_start = start_dt + timedelta(minutes=shift.grace_minutes or 0)
        delta = check_in_at - allowed_start
        return max(0, floor(delta.total_seconds() / 60))

    def _attendance_status_from_record(self, record: AttendanceRecord) -> str:
        if record.status:
            return record.status
        return "present"

    def _record_read(self, record: AttendanceRecord) -> AttendanceRecordRead:
        employee_name = getattr(record.employee, "full_name", f"Employee {record.employee_id}")
        shift_name = getattr(record.shift, "name", None) if record.shift else None
        return AttendanceRecordRead(
            id=record.id,
            employee_id=record.employee_id,
            employee_name=employee_name,
            attendance_date=record.attendance_date,
            check_in_at=record.check_in_at,
            check_out_at=record.check_out_at,
            work_mode=record.work_mode,
            check_in_source=record.check_in_source,
            check_out_source=record.check_out_source,
            status=record.status,
            shift_name=shift_name,
            total_work_minutes=record.total_work_minutes,
            late_minutes=record.late_minutes,
            early_leave_minutes=record.early_leave_minutes,
        )

    # ------------------------------------------------------------------
    # Query methods
    # ------------------------------------------------------------------

    def list_records(
        self,
        *,
        employee_id: int | None = None,
        department_id: int | None = None,
        status: str | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
        page: int | None = None,
        page_size: int | None = None,
    ) -> tuple[list[AttendanceRecordRead], int]:
        normalized_page, normalized_page_size = self._normalize_page(page, page_size)
        visible_ids = set(self._employee_scope_ids())

        if employee_id is not None:
            visible_ids &= {employee_id}

        if department_id is not None:
            department_employee_ids = {
                row.id
                for row in self.db.query(Employee.id)
                .filter(
                    Employee.department_id == department_id,
                    Employee.status == "active",
                )
                .all()
            }
            visible_ids &= department_employee_ids

        if not visible_ids:
            return [], 0

        rows, total = attendance_repo.list_records(
            self.db,
            employee_ids=sorted(visible_ids),
            status=status,
            date_from=date_from,
            date_to=date_to,
            page=normalized_page,
            page_size=normalized_page_size,
        )
        return [self._record_read(row) for row in rows], total

    def _today_records(self, employee_ids: Iterable[int], attendance_date: date) -> list[AttendanceRecord]:
        return (
            self.db.query(AttendanceRecord)
            .options(joinedload(AttendanceRecord.employee), joinedload(AttendanceRecord.shift))
            .filter(
                AttendanceRecord.employee_id.in_(list(employee_ids)),
                AttendanceRecord.attendance_date == attendance_date,
            )
            .order_by(AttendanceRecord.check_in_at.desc())
            .all()
        )

    def get_summary(self) -> AttendanceSummary:
        attendance_date = self._today_local()
        employee_ids = self._employee_scope_ids(attendance_date)
        if not employee_ids:
            return AttendanceSummary()

        records = self._today_records(employee_ids, attendance_date)
        recent_records = [self._record_read(record) for record in records[:10]]
        return AttendanceSummary(
            present_today=sum(
                1 for record in records if record.check_out_at is not None and record.status != "absent"
            ),
            late_check_ins=sum(1 for record in records if (record.late_minutes or 0) > 0),
            remote_staff=sum(1 for record in records if record.work_mode == "remote"),
            open_exceptions=sum(1 for record in records if record.check_out_at is None),
            recent_records=recent_records,
        )

    def get_today(self, employee_id: int | None = None) -> AttendanceTodayRead:
        target_employee = self._resolve_target_employee(employee_id)
        attendance_date = self._today_local()
        record = attendance_repo.get_by_employee_and_date(self.db, target_employee.id, attendance_date)
        if not record:
            raise AttendanceServiceError(
                error_code="attendance_not_found",
                message="Attendance record not found.",
                status_code=404,
            )

        status = self.get_status(target_employee.id)
        record_read = self._record_read(record)
        return AttendanceTodayRead(
            **record_read.model_dump(),
            can_check_in=status.can_check_in,
            can_check_out=status.can_check_out,
            reason=status.reason,
        )

    def get_status(self, employee_id: int | None = None) -> AttendanceStatusRead:
        target_employee = self._resolve_target_employee(employee_id)
        attendance_date = self._today_local()
        shift_assignment = self._get_shift_assignment(target_employee.id, attendance_date)
        if not shift_assignment or not shift_assignment.shift:
            raise AttendanceServiceError(
                error_code="no_shift_configured",
                message="No shift is assigned for today.",
                status_code=422,
            )

        record = attendance_repo.get_by_employee_and_date(self.db, target_employee.id, attendance_date)
        if record and record.check_out_at is None:
            return AttendanceStatusRead(
                employee_id=target_employee.id,
                attendance_date=attendance_date,
                can_check_in=False,
                can_check_out=True,
                reason="check_out_pending",
                shift_name=shift_assignment.shift.name,
                check_in_at=record.check_in_at,
                check_out_at=record.check_out_at,
                open_record_id=record.id,
            )

        if record and record.check_out_at is not None:
            return AttendanceStatusRead(
                employee_id=target_employee.id,
                attendance_date=attendance_date,
                can_check_in=False,
                can_check_out=False,
                reason="already_checked_in",
                shift_name=shift_assignment.shift.name,
                check_in_at=record.check_in_at,
                check_out_at=record.check_out_at,
                open_record_id=record.id,
            )

        return AttendanceStatusRead(
            employee_id=target_employee.id,
            attendance_date=attendance_date,
            can_check_in=True,
            can_check_out=False,
            reason=None,
            shift_name=shift_assignment.shift.name,
        )

    def get_calendar(
        self,
        *,
        employee_id: int | None = None,
        year: int | None = None,
        month: int | None = None,
    ) -> list[AttendanceCalendarDayRead]:
        target_employee = self._resolve_target_employee(employee_id)
        today = self._today_local()
        year = year or today.year
        month = month or today.month

        first_day = date(year, month, 1)
        if month == 12:
            next_month = date(year + 1, 1, 1)
        else:
            next_month = date(year, month + 1, 1)
        last_day = next_month - timedelta(days=1)

        records = {
            record.attendance_date: record
            for record in attendance_repo.list_for_employee_and_month(
                self.db,
                target_employee.id,
                first_day,
                last_day,
            )
        }

        calendar: list[AttendanceCalendarDayRead] = []
        current_day = first_day
        while current_day <= last_day:
            record = records.get(current_day)
            shift_assignment = self._get_shift_assignment(target_employee.id, current_day)
            shift = shift_assignment.shift if shift_assignment else None
            is_holiday = self._holiday_for_date(current_day, target_employee.id)
            is_week_off = bool(shift and self._week_off_for_date(shift, current_day))

            if record:
                status = self._attendance_status_from_record(record)
            elif is_holiday:
                status = "holiday"
            elif is_week_off:
                status = "week_off"
            else:
                status = "absent"

            calendar.append(
                AttendanceCalendarDayRead(
                    attendance_date=current_day,
                    status=status,
                    check_in_at=record.check_in_at if record else None,
                    check_out_at=record.check_out_at if record else None,
                    is_holiday=is_holiday,
                    is_week_off=is_week_off,
                    has_shift=shift is not None,
                    shift_name=shift.name if shift else None,
                    work_mode=record.work_mode if record else None,
                )
            )
            current_day += timedelta(days=1)

        return calendar

    # ------------------------------------------------------------------
    # Mutation methods
    # ------------------------------------------------------------------

    def check_in(self, payload: AttendanceCheckInRequest) -> AttendanceRecordRead:
        target_employee = self._resolve_target_employee(payload.employee_id)
        if target_employee.status != "active":
            raise AttendanceServiceError(
                error_code="employee_inactive",
                message="Employee is inactive.",
                status_code=403,
            )

        check_in_at = payload.check_in_at or self._now_utc()
        local_check_in = self._to_local(check_in_at)
        attendance_date = local_check_in.date()
        work_mode = _ensure_allowed(payload.work_mode, ALLOWED_WORK_MODES, "work_mode")
        source = _ensure_allowed(payload.check_in_source, ALLOWED_ATTENDANCE_SOURCES, "check_in_source")

        existing = attendance_repo.get_by_employee_and_date(
            self.db,
            target_employee.id,
            attendance_date,
        )
        if existing:
            raise AttendanceServiceError(
                error_code="duplicate_check_in",
                message="Attendance already exists for this date.",
                status_code=409,
            )

        open_record = attendance_repo.find_open_record(self.db, target_employee.id)
        if open_record:
            raise AttendanceServiceError(
                error_code="open_record_exists",
                message="A previous attendance record is still open.",
                status_code=409,
            )

        shift_assignment = self._get_shift_assignment(target_employee.id, attendance_date)
        if not shift_assignment or not shift_assignment.shift:
            raise AttendanceServiceError(
                error_code="no_shift_configured",
                message="No shift is assigned for today.",
                status_code=422,
            )

        late_minutes = self._late_minutes(shift_assignment.shift, local_check_in, attendance_date)
        status = "late" if late_minutes > 0 else "checked_in"

        record = attendance_repo.create_record(
            self.db,
            {
                "employee_id": target_employee.id,
                "shift_id": shift_assignment.shift.id,
                "attendance_date": attendance_date,
                "check_in_at": self._to_utc(check_in_at),
                "check_out_at": None,
                "work_mode": work_mode,
                "check_in_source": source,
                "check_out_source": None,
                "total_work_minutes": None,
                "late_minutes": late_minutes,
                "early_leave_minutes": None,
                "status": status,
            },
        )
        self.db.commit()
        self.db.refresh(record)
        return self._record_read(
            self.db.query(AttendanceRecord)
            .options(joinedload(AttendanceRecord.employee), joinedload(AttendanceRecord.shift))
            .filter(AttendanceRecord.id == record.id)
            .first()
            or record
        )

    def check_out(self, payload: AttendanceCheckOutRequest) -> AttendanceRecordRead:
        target_employee = self._resolve_target_employee(payload.employee_id)
        check_out_at = payload.check_out_at or self._now_utc()
        local_check_out = self._to_local(check_out_at)

        open_record = attendance_repo.find_open_record(self.db, target_employee.id)
        if not open_record:
            raise AttendanceServiceError(
                error_code="open_record_missing",
                message="No open attendance record exists.",
                status_code=409,
            )

        shift_assignment = self._get_shift_assignment(target_employee.id, open_record.attendance_date)
        if not shift_assignment or not shift_assignment.shift:
            raise AttendanceServiceError(
                error_code="no_shift_configured",
                message="No shift is assigned for this attendance date.",
                status_code=422,
            )

        check_in_local = self._to_local(open_record.check_in_at)
        if local_check_out < check_in_local:
            raise AttendanceServiceError(
                error_code="invalid_checkout_time",
                message="Check-out cannot be earlier than check-in.",
                status_code=422,
            )

        shift_start, shift_end = self._shift_window(shift_assignment.shift, open_record.attendance_date)
        total_work_minutes = max(0, floor((local_check_out - check_in_local).total_seconds() / 60))
        early_leave_minutes = max(0, floor((shift_end - local_check_out).total_seconds() / 60))
        if local_check_out >= shift_end:
            early_leave_minutes = 0

        if total_work_minutes < int(shift_assignment.shift.short_leave_hours * 60):
            status = "short_leave"
        elif total_work_minutes < int(shift_assignment.shift.half_day_hours * 60):
            status = "half_day"
        elif (open_record.late_minutes or 0) > 0:
            status = "late"
        else:
            status = "present"

        updated = attendance_repo.update_record(
            self.db,
            open_record,
            {
                "check_out_at": self._to_utc(check_out_at),
                "check_out_source": _ensure_allowed(
                    payload.check_out_source,
                    ALLOWED_ATTENDANCE_SOURCES,
                    "check_out_source",
                ),
                "total_work_minutes": total_work_minutes,
                "early_leave_minutes": early_leave_minutes,
                "status": status,
            },
        )
        self.db.commit()
        self.db.refresh(updated)
        refreshed = (
            self.db.query(AttendanceRecord)
            .options(joinedload(AttendanceRecord.employee), joinedload(AttendanceRecord.shift))
            .filter(AttendanceRecord.id == updated.id)
            .first()
        )
        return self._record_read(refreshed or updated)


def make_attendance_service(db: Session, current_user: CurrentUser) -> AttendanceService:
    return AttendanceService(db, current_user)

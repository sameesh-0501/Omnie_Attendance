"""Attendance regularization business service."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

from sqlalchemy.orm import Session, joinedload

from core.config import config
from domain.attendance import service as attendance_repo
from domain.attendance.models import AttendanceRecord
from domain.attendance_regularizations import service as regularization_repo
from domain.attendance_regularizations.models import AttendanceRegularization
from domain.attendance_regularizations.schemas import (
    AttendanceRegularizationCreate,
    AttendanceRegularizationRead,
    AttendanceRegularizationReview,
)
from domain.auth import CurrentUser
from domain.employee.model import Employee
from services.attendance_service import AttendanceServiceError, make_attendance_service


class AttendanceRegularizationService:
    def __init__(self, db: Session, current_user: CurrentUser) -> None:
        self.db = db
        self.current_user = current_user
        self.settings = config()
        self.attendance_service = make_attendance_service(db, current_user)

    def _now_utc(self) -> datetime:
        return datetime.now(UTC)

    def _current_employee(self) -> Employee:
        return self.attendance_service._current_employee()

    def _has_admin_access(self) -> bool:
        return self.attendance_service._is_admin_or_hr()

    def _is_visible(self, employee_id: int) -> bool:
        if self._has_admin_access():
            return True
        return employee_id in self.attendance_service._employee_scope_ids()

    def _serialize(self, row: AttendanceRegularization) -> AttendanceRegularizationRead:
        return AttendanceRegularizationRead.model_validate(row)

    def _validate_window(self, attendance_date: date) -> None:
        today = self.attendance_service._today_local()
        if attendance_date > today:
            raise AttendanceServiceError(
                error_code="invalid_regularization_date",
                message="Regularization cannot be created for a future date.",
                status_code=422,
            )

        if attendance_date < today - timedelta(days=self.settings.attendance_regularization_days):
            raise AttendanceServiceError(
                error_code="regularization_window_closed",
                message="Regularization window is closed for this attendance date.",
                status_code=422,
            )

    def list_regularizations(
        self,
        *,
        employee_id: int | None = None,
        department_id: int | None = None,
        status: str | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
        page: int | None = None,
        page_size: int | None = None,
    ) -> tuple[list[AttendanceRegularizationRead], int]:
        normalized_page, normalized_page_size = self.attendance_service._normalize_page(page, page_size)
        visible_ids = set(self.attendance_service._employee_scope_ids())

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

        rows, total = regularization_repo.list_regularizations(
            self.db,
            employee_ids=sorted(visible_ids),
            status=status,
            date_from=date_from,
            date_to=date_to,
            page=normalized_page,
            page_size=normalized_page_size,
        )
        return [self._serialize(row) for row in rows], total

    def get_regularization(self, regularization_id: int) -> AttendanceRegularizationRead:
        row = regularization_repo.get_by_id(self.db, regularization_id)
        if not row or not self._is_visible(row.employee_id):
            raise AttendanceServiceError(
                error_code="regularization_not_found",
                message="Regularization not found.",
                status_code=404,
            )
        return self._serialize(row)

    def create_regularization(
        self,
        payload: AttendanceRegularizationCreate,
        *,
        employee_id: int | None = None,
    ) -> AttendanceRegularizationRead:
        target_employee = self.attendance_service._resolve_target_employee(employee_id)
        if not self._is_visible(target_employee.id):
            raise AttendanceServiceError(
                error_code="forbidden",
                message="You do not have access to this employee.",
                status_code=403,
            )

        self._validate_window(payload.attendance_date)
        if regularization_repo.get_pending_for_employee(
            self.db,
            target_employee.id,
            payload.attendance_date,
        ):
            raise AttendanceServiceError(
                error_code="pending_regularization_exists",
                message="A pending regularization already exists for this date.",
                status_code=409,
            )

        reason = payload.reason.strip()
        if not reason:
            raise AttendanceServiceError(
                error_code="invalid_regularization_reason",
                message="Reason cannot be empty.",
                status_code=422,
            )

        regularization = regularization_repo.create_regularization(
            self.db,
            {
                "employee_id": target_employee.id,
                "attendance_record_id": None,
                "attendance_date": payload.attendance_date,
                "requested_check_in_at": payload.requested_check_in_at,
                "requested_check_out_at": payload.requested_check_out_at,
                "reason": reason,
                "status": "pending",
                "reviewed_by": None,
                "reviewed_at": None,
                "review_comment": None,
                "cancellation_reason": None,
            },
        )
        self.db.commit()
        self.db.refresh(regularization)
        return self._serialize(regularization)

    def cancel_regularization(
        self,
        regularization_id: int,
        cancellation_reason: str,
    ) -> AttendanceRegularizationRead:
        row = regularization_repo.get_by_id(self.db, regularization_id)
        if not row:
            raise AttendanceServiceError(
                error_code="regularization_not_found",
                message="Regularization not found.",
                status_code=404,
            )

        current_employee = self._current_employee()
        if row.employee_id != current_employee.id:
            raise AttendanceServiceError(
                error_code="forbidden",
                message="You do not have access to this regularization.",
                status_code=403,
            )

        if row.status != "pending":
            raise AttendanceServiceError(
                error_code="invalid_regularization_state",
                message="Only pending regularizations can be cancelled.",
                status_code=409,
            )

        reason = cancellation_reason.strip()
        if not reason:
            raise AttendanceServiceError(
                error_code="invalid_cancellation_reason",
                message="Cancellation reason cannot be empty.",
                status_code=422,
            )

        regularization_repo.update_regularization(
            self.db,
            row,
            {
                "status": "cancelled",
                "cancellation_reason": reason,
                "reviewed_at": self._now_utc(),
            },
        )
        self.db.commit()
        self.db.refresh(row)
        return self._serialize(row)

    def review_regularization(
        self,
        regularization_id: int,
        payload: AttendanceRegularizationReview,
    ) -> AttendanceRegularizationRead:
        row = regularization_repo.get_by_id(self.db, regularization_id)
        if not row:
            raise AttendanceServiceError(
                error_code="regularization_not_found",
                message="Regularization not found.",
                status_code=404,
            )

        if row.status != "pending":
            raise AttendanceServiceError(
                error_code="invalid_regularization_state",
                message="Only pending regularizations can be reviewed.",
                status_code=409,
            )

        reviewer_employee = None
        if not self._has_admin_access():
            reviewer_employee = self._current_employee()

        if reviewer_employee and row.employee_id == reviewer_employee.id:
            raise AttendanceServiceError(
                error_code="forbidden",
                message="Self-review is not allowed.",
                status_code=403,
            )
        if not self._has_admin_access() and row.employee_id not in self.attendance_service._employee_scope_ids():
            raise AttendanceServiceError(
                error_code="regularization_not_found",
                message="Regularization not found.",
                status_code=404,
            )

        if not payload.approve and not (payload.review_comment and payload.review_comment.strip()):
            raise AttendanceServiceError(
                error_code="review_comment_required",
                message="Review comment is required when rejecting a regularization.",
                status_code=422,
            )

        review_comment = payload.review_comment.strip() if payload.review_comment else None
        if payload.approve and review_comment == "":
            review_comment = None

        if payload.approve:
            self._apply_approval(row)
            row.status = "approved"
        else:
            row.status = "rejected"

        row.review_comment = review_comment
        row.reviewed_by = reviewer_employee.id if reviewer_employee else None
        row.reviewed_at = self._now_utc()
        self.db.commit()
        self.db.refresh(row)
        return self._serialize(row)

    def _apply_approval(self, row: AttendanceRegularization) -> None:
        attendance_record = (
            self.db.query(AttendanceRecord)
            .options(joinedload(AttendanceRecord.employee), joinedload(AttendanceRecord.shift))
            .filter(
                AttendanceRecord.employee_id == row.employee_id,
                AttendanceRecord.attendance_date == row.attendance_date,
            )
            .first()
        )

        if not attendance_record and not row.requested_check_in_at:
            raise AttendanceServiceError(
                error_code="missing_check_in_time",
                message="A check-in time is required to approve this regularization.",
                status_code=422,
            )

        if attendance_record is None:
            target_employee = self.attendance_service._resolve_target_employee(row.employee_id)
            shift_assignment = self.attendance_service._get_shift_assignment(
                target_employee.id,
                row.attendance_date,
            )
            if not shift_assignment or not shift_assignment.shift:
                raise AttendanceServiceError(
                    error_code="no_shift_configured",
                    message="No shift is assigned for this attendance date.",
                    status_code=422,
                )

            check_in_at = row.requested_check_in_at or self.attendance_service._now_utc()
            local_check_in = self.attendance_service._to_local(check_in_at)
            late_minutes = self.attendance_service._late_minutes(
                shift_assignment.shift,
                local_check_in,
                row.attendance_date,
            )
            total_work_minutes = None
            early_leave_minutes = None
            status = "late" if late_minutes > 0 else "present"
            check_out_at = None
            if row.requested_check_out_at:
                check_out_at = self.attendance_service._to_utc(row.requested_check_out_at)
                local_check_out = self.attendance_service._to_local(row.requested_check_out_at)
                if local_check_out < local_check_in:
                    raise AttendanceServiceError(
                        error_code="invalid_regularization_time",
                        message="Requested check-out cannot be earlier than requested check-in.",
                        status_code=422,
                    )
                _shift_start, shift_end = self.attendance_service._shift_window(
                    shift_assignment.shift,
                    row.attendance_date,
                )
                total_work_minutes = max(
                    0,
                    int((local_check_out - local_check_in).total_seconds() / 60),
                )
                early_leave_minutes = max(0, int((shift_end - local_check_out).total_seconds() / 60))
                if local_check_out >= shift_end:
                    early_leave_minutes = 0
                if total_work_minutes < int(shift_assignment.shift.short_leave_hours * 60):
                    status = "short_leave"
                elif total_work_minutes < int(shift_assignment.shift.half_day_hours * 60):
                    status = "half_day"
                elif late_minutes > 0:
                    status = "late"
                else:
                    status = "present"

            attendance_record = attendance_repo.create_record(
                self.db,
                {
                    "employee_id": row.employee_id,
                    "shift_id": shift_assignment.shift.id,
                    "attendance_date": row.attendance_date,
                    "check_in_at": self.attendance_service._to_utc(check_in_at),
                    "check_out_at": check_out_at,
                    "work_mode": "office",
                    "check_in_source": "manual",
                    "check_out_source": "manual" if row.requested_check_out_at else None,
                    "total_work_minutes": total_work_minutes,
                    "late_minutes": late_minutes,
                    "early_leave_minutes": early_leave_minutes,
                    "status": status,
                },
            )
            row.attendance_record_id = attendance_record.id
            return

        if row.requested_check_in_at:
            attendance_record.check_in_at = self.attendance_service._to_utc(row.requested_check_in_at)
        if row.requested_check_out_at:
            attendance_record.check_out_at = self.attendance_service._to_utc(row.requested_check_out_at)
            attendance_record.check_out_source = "manual"

        local_check_in = self.attendance_service._to_local(attendance_record.check_in_at)
        shift_assignment = self.attendance_service._get_shift_assignment(
            attendance_record.employee_id,
            attendance_record.attendance_date,
        )
        if not shift_assignment or not shift_assignment.shift:
            raise AttendanceServiceError(
                error_code="no_shift_configured",
                message="No shift is assigned for this attendance date.",
                status_code=422,
            )

        late_minutes = self.attendance_service._late_minutes(
            shift_assignment.shift,
            local_check_in,
            attendance_record.attendance_date,
        )
        attendance_record.late_minutes = late_minutes

        if attendance_record.check_out_at:
            local_check_out = self.attendance_service._to_local(attendance_record.check_out_at)
            _shift_start, shift_end = self.attendance_service._shift_window(
                shift_assignment.shift,
                attendance_record.attendance_date,
            )
            total_work_minutes = max(
                0,
                int((local_check_out - local_check_in).total_seconds() / 60),
            )
            early_leave_minutes = max(0, int((shift_end - local_check_out).total_seconds() / 60))
            if local_check_out >= shift_end:
                early_leave_minutes = 0

            attendance_record.total_work_minutes = total_work_minutes
            attendance_record.early_leave_minutes = early_leave_minutes
            if total_work_minutes < int(shift_assignment.shift.short_leave_hours * 60):
                attendance_record.status = "short_leave"
            elif total_work_minutes < int(shift_assignment.shift.half_day_hours * 60):
                attendance_record.status = "half_day"
            elif late_minutes > 0:
                attendance_record.status = "late"
            else:
                attendance_record.status = "present"
        else:
            attendance_record.status = "late" if late_minutes > 0 else "present"

        row.attendance_record_id = attendance_record.id


def make_regularization_service(
    db: Session,
    current_user: CurrentUser,
) -> AttendanceRegularizationService:
    return AttendanceRegularizationService(db, current_user)

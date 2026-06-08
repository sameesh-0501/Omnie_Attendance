"""Leave business logic."""

from datetime import date, timedelta

from domain.attendance.service import create_or_update_leave_attendance
from domain.employee.service import get_by_email as get_employee_by_email
from domain.employee.service import get_by_id as get_employee_by_id
from domain.holidays.service import is_holiday
from domain.leave.model import LeaveRequest, LeaveStatus
from domain.leave.service import (
    check_overlap,
    create_leave_type,
    create_request,
    get_leave_type_by_id,
    get_request_by_id,
    list_leave_types,
    list_pending_requests,
    list_requests_by_employee,
    update_request_status,
)


def _role_set(current_user) -> set[str]:
    return {
        role.strip().lower()
        for role in getattr(current_user, "roles", [])
        if str(role).strip()
    }


def _has_any_role(current_user, *roles: str) -> bool:
    user_roles = _role_set(current_user)
    required_roles = {role.lower() for role in roles}
    return not user_roles.isdisjoint(required_roles)


def _resolve_employee(db, current_user):
    email = getattr(current_user, "email", None)
    if email:
        employee = get_employee_by_email(db, email)
        if employee:
            return employee

    user_id = getattr(current_user, "id", None)
    try:
        numeric_user_id = int(user_id)
    except (TypeError, ValueError):
        return None

    return get_employee_by_id(db, numeric_user_id)


def _require_employee_id(db, current_user) -> int:
    employee = _resolve_employee(db, current_user)
    if not employee:
        raise ValueError("No employee record found for the current user")
    return employee.id


def _count_working_days(db, employee_id: int, start_date: date, end_date: date):
    total_days = 0
    current_day = start_date

    while current_day <= end_date:
        if current_day.weekday() < 5 and not is_holiday(db, current_day, employee_id):
            total_days += 1
        current_day += timedelta(days=1)

    return total_days


def _count_leave_days_for_period(db, employee_id: int, leave_type_id: int, start_date: date, end_date: date):
    return (
        db.query(LeaveRequest)
        .filter(
            LeaveRequest.employee_id == employee_id,
            LeaveRequest.leave_type_id == leave_type_id,
            LeaveRequest.status == LeaveStatus.approved,
            LeaveRequest.start_date <= end_date,
            LeaveRequest.end_date >= start_date,
        )
        .all()
    )


def _count_approved_leave_days(db, employee_id: int, leave_type_id: int, year: int):
    year_start = date(year, 1, 1)
    year_end = date(year, 12, 31)
    total_days = 0

    for request in _count_leave_days_for_period(db, employee_id, leave_type_id, year_start, year_end):
        period_start = max(request.start_date, year_start)
        period_end = min(request.end_date, year_end)
        total_days += _count_working_days(db, employee_id, period_start, period_end)

    return total_days


def create_new_leave_type(db, data, current_user):
    return create_leave_type(db, data.model_dump())


def get_all_leave_types(db):
    return list_leave_types(db)


def get_my_leave_requests(db, current_user):
    employee_id = _require_employee_id(db, current_user)
    return list_requests_by_employee(db, employee_id)


def get_pending_leave_requests(db, current_user):
    if _has_any_role(current_user, "admin", "hr"):
        return list_pending_requests(db, is_hr=True)

    if _has_any_role(current_user, "manager"):
        manager_employee = _resolve_employee(db, current_user)
        if not manager_employee:
            return []

        return list_pending_requests(db, manager_id=manager_employee.id, is_hr=False)

    return []


def apply_for_leave(db, data, current_user):
    employee_id = _require_employee_id(db, current_user)

    leave_type = get_leave_type_by_id(db, data.leave_type_id)
    if not leave_type:
        raise ValueError("Leave type not found")

    if check_overlap(db, employee_id, data.start_date, data.end_date):
        raise ValueError(
            "Leave request overlaps with an existing pending or approved request"
        )

    total_days = _count_working_days(
        db,
        employee_id,
        data.start_date,
        data.end_date,
    )
    if total_days <= 0:
        raise ValueError("No working days found for the selected range")

    if leave_type.max_days_per_year > 0:
        current_year = data.start_date.year
        used_days = _count_approved_leave_days(
            db,
            employee_id,
            data.leave_type_id,
            current_year,
        )
        remaining_days = max(leave_type.max_days_per_year - used_days, 0)
        if total_days > remaining_days:
            raise ValueError(
                f"Only {remaining_days} days of {leave_type.name} are left."
            )

    return create_request(
        db,
        employee_id,
        data.leave_type_id,
        data.start_date,
        data.end_date,
        total_days,
        data.reason,
    )


def _can_manage_request(db, current_user, request):
    if _has_any_role(current_user, "admin", "hr"):
        return True

    if _has_any_role(current_user, "manager"):
        manager_employee = _resolve_employee(db, current_user)
        if not manager_employee:
            return False

        employee = get_employee_by_id(db, request.employee_id)
        return bool(employee and employee.manager_id == manager_employee.id)

    return False


def approve_leave(db, leave_id: int, current_user):
    request = get_request_by_id(db, leave_id)
    if not request:
        return None

    if request.status != LeaveStatus.pending:
        raise ValueError("Only pending requests can be approved")

    if not _can_manage_request(db, current_user, request):
        raise ValueError("Not authorized to approve this leave request")

    actor_employee = _resolve_employee(db, current_user)
    approved_request = update_request_status(
        db,
        request,
        LeaveStatus.approved,
        approved_by=actor_employee.id if actor_employee else None,
    )

    _sync_leave_attendance(db, approved_request)
    return approved_request


def reject_leave(db, leave_id: int, rejection_reason: str, current_user):
    request = get_request_by_id(db, leave_id)
    if not request:
        return None

    if request.status != LeaveStatus.pending:
        raise ValueError("Only pending requests can be rejected")

    if not _can_manage_request(db, current_user, request):
        raise ValueError("Not authorized to reject this leave request")

    actor_employee = _resolve_employee(db, current_user)
    return update_request_status(
        db,
        request,
        LeaveStatus.rejected,
        approved_by=actor_employee.id if actor_employee else None,
        rejection_reason=rejection_reason,
    )


def cancel_leave(db, leave_id: int, current_user):
    request = get_request_by_id(db, leave_id)
    if not request:
        return None

    employee_id = _require_employee_id(db, current_user)

    if request.employee_id != employee_id:
        raise ValueError("You can only cancel your own leave request")

    if request.status != LeaveStatus.pending:
        raise ValueError("Only pending requests can be cancelled")

    return update_request_status(db, request, LeaveStatus.cancelled)


def get_leave_summary(db, current_user):
    employee_id = _require_employee_id(db, current_user)
    current_year = date.today().year
    summary = []

    for leave_type in list_leave_types(db):
        taken = _count_approved_leave_days(db, employee_id, leave_type.id, current_year)
        total_allowed = leave_type.max_days_per_year
        remaining = max(total_allowed - taken, 0)
        summary.append(
            {
                "leave_type": leave_type.name,
                "total_allowed": total_allowed,
                "taken": taken,
                "left": remaining,
            }
        )

    return {"leave_summary": summary}


def _sync_leave_attendance(db, request):
    current_day = request.start_date

    while current_day <= request.end_date:
        if current_day.weekday() < 5 and not is_holiday(db, current_day, request.employee_id):
            create_or_update_leave_attendance(db, request.employee_id, current_day)
        current_day += timedelta(days=1)

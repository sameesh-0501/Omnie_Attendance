# app/domain/leave/service.py
"""Leave database queries."""

from datetime import datetime

from sqlalchemy import and_, or_
from sqlalchemy.orm import Session, selectinload

from domain.employee.model import Employee
from domain.leave.model import LeaveRequest, LeaveStatus, LeaveType


def _request_query(db: Session):
    return db.query(LeaveRequest).options(selectinload(LeaveRequest.leave_type))


def create_leave_type(db: Session, data: dict):
    if db.query(LeaveType).filter(LeaveType.name == data["name"]).first():
        raise ValueError("Leave type with this name already exists")

    new_leave_type = LeaveType(**data)
    db.add(new_leave_type)
    db.commit()
    db.refresh(new_leave_type)
    return new_leave_type


def get_leave_type_by_id(db: Session, leave_type_id: int):
    return db.query(LeaveType).filter(LeaveType.id == leave_type_id).first()


def list_leave_types(db: Session):
    return db.query(LeaveType).all()


def create_request(
    db: Session,
    employee_id: int,
    leave_type_id: int,
    start_date,
    end_date,
    total_days: int,
    reason: str,
):
    new_request = LeaveRequest(
        employee_id=employee_id,
        leave_type_id=leave_type_id,
        start_date=start_date,
        end_date=end_date,
        total_days=total_days,
        reason=reason,
        status=LeaveStatus.pending,
    )
    db.add(new_request)
    db.commit()
    return get_request_by_id(db, new_request.id)


def get_request_by_id(db: Session, request_id: int):
    return _request_query(db).filter(LeaveRequest.id == request_id).first()


def update_request_status(
    db: Session,
    request: LeaveRequest,
    status: LeaveStatus,
    approved_by: int = None,
    rejection_reason: str = None,
):
    request.status = status
    request.approved_by = approved_by
    request.rejection_reason = rejection_reason
    request.reviewed_at = datetime.utcnow()
    db.commit()
    return get_request_by_id(db, request.id)


def check_overlap(db: Session, employee_id: int, start_date, end_date) -> bool:
    return (
        db.query(LeaveRequest)
        .filter(
            LeaveRequest.employee_id == employee_id,
            LeaveRequest.status.in_([LeaveStatus.pending, LeaveStatus.approved]),
            or_(
                and_(
                    LeaveRequest.start_date <= start_date,
                    LeaveRequest.end_date >= start_date,
                ),
                and_(
                    LeaveRequest.start_date <= end_date,
                    LeaveRequest.end_date >= end_date,
                ),
                and_(
                    LeaveRequest.start_date >= start_date,
                    LeaveRequest.end_date <= end_date,
                ),
            ),
        )
        .first()
        is not None
    )


def has_approved_leave_on_date(db: Session, employee_id: int, leave_date) -> bool:
    return (
        db.query(LeaveRequest)
        .filter(
            LeaveRequest.employee_id == employee_id,
            LeaveRequest.status == LeaveStatus.approved,
            LeaveRequest.start_date <= leave_date,
            LeaveRequest.end_date >= leave_date,
        )
        .first()
        is not None
    )


def list_requests_by_employee(db: Session, employee_id: int):
    return (
        _request_query(db)
        .filter(LeaveRequest.employee_id == employee_id)
        .order_by(LeaveRequest.applied_at.desc())
        .all()
    )


def list_pending_requests(db: Session, manager_id: int = None, is_hr: bool = False):
    query = _request_query(db).filter(LeaveRequest.status == LeaveStatus.pending)

    if is_hr:
        return query.order_by(LeaveRequest.applied_at.desc()).all()

    if manager_id is None:
        return []

    direct_report_ids = [
        row.id
        for row in db.query(Employee.id).filter(Employee.manager_id == manager_id).all()
    ]
    if not direct_report_ids:
        return []

    return (
        query.filter(LeaveRequest.employee_id.in_(direct_report_ids))
        .order_by(LeaveRequest.applied_at.desc())
        .all()
    )

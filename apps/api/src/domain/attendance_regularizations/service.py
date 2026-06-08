"""Attendance regularization repository helpers."""

from __future__ import annotations

from datetime import date

from sqlalchemy.orm import Session

from domain.attendance_regularizations.models import AttendanceRegularization


def get_by_id(db: Session, regularization_id: int) -> AttendanceRegularization | None:
    return (
        db.query(AttendanceRegularization)
        .filter(AttendanceRegularization.id == regularization_id)
        .first()
    )


def get_pending_for_employee(
    db: Session,
    employee_id: int,
    attendance_date: date,
) -> AttendanceRegularization | None:
    return (
        db.query(AttendanceRegularization)
        .filter(
            AttendanceRegularization.employee_id == employee_id,
            AttendanceRegularization.attendance_date == attendance_date,
            AttendanceRegularization.status == "pending",
        )
        .first()
    )


def create_regularization(
    db: Session,
    regularization_data: dict,
) -> AttendanceRegularization:
    regularization = AttendanceRegularization(**regularization_data)
    db.add(regularization)
    db.flush()
    return regularization


def update_regularization(
    db: Session,
    regularization: AttendanceRegularization,
    update_data: dict,
) -> AttendanceRegularization:
    for key, value in update_data.items():
        setattr(regularization, key, value)
    db.flush()
    return regularization


def list_regularizations(
    db: Session,
    *,
    employee_ids: list[int] | None = None,
    status: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[AttendanceRegularization], int]:
    query = db.query(AttendanceRegularization).order_by(
        AttendanceRegularization.created_at.desc()
    )

    if employee_ids:
        query = query.filter(AttendanceRegularization.employee_id.in_(employee_ids))

    if status:
        query = query.filter(AttendanceRegularization.status == status)

    if date_from:
        query = query.filter(AttendanceRegularization.attendance_date >= date_from)

    if date_to:
        query = query.filter(AttendanceRegularization.attendance_date <= date_to)

    total = query.count()
    rows = query.offset((page - 1) * page_size).limit(page_size).all()
    return rows, total

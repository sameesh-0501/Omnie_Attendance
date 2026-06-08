"""Attendance repository helpers.

This module intentionally stays close to the database layer.
Business rules live in ``services.attendance_service``.
"""

from __future__ import annotations

from datetime import date

from sqlalchemy.orm import Session, joinedload

from domain.attendance.models import AttendanceRecord


def get_by_id(db: Session, record_id: int) -> AttendanceRecord | None:
    return db.query(AttendanceRecord).filter(AttendanceRecord.id == record_id).first()


def get_by_employee_and_date(
    db: Session,
    employee_id: int,
    attendance_date: date,
) -> AttendanceRecord | None:
    return (
        db.query(AttendanceRecord)
        .filter(
            AttendanceRecord.employee_id == employee_id,
            AttendanceRecord.attendance_date == attendance_date,
        )
        .first()
    )


def find_open_record(db: Session, employee_id: int) -> AttendanceRecord | None:
    return (
        db.query(AttendanceRecord)
        .filter(
            AttendanceRecord.employee_id == employee_id,
            AttendanceRecord.check_out_at.is_(None),
        )
        .order_by(AttendanceRecord.check_in_at.desc())
        .first()
    )


def lock_record(db: Session, record_id: int) -> AttendanceRecord | None:
    return (
        db.query(AttendanceRecord)
        .filter(AttendanceRecord.id == record_id)
        .with_for_update()
        .first()
    )


def create_record(db: Session, record_data: dict) -> AttendanceRecord:
    record = AttendanceRecord(**record_data)
    db.add(record)
    db.flush()
    return record


def update_record(
    db: Session,
    record: AttendanceRecord,
    update_data: dict,
) -> AttendanceRecord:
    for key, value in update_data.items():
        setattr(record, key, value)
    db.flush()
    return record


def list_records(
    db: Session,
    *,
    employee_ids: list[int] | None = None,
    status: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[AttendanceRecord], int]:
    query = (
        db.query(AttendanceRecord)
        .options(
            joinedload(AttendanceRecord.employee),
            joinedload(AttendanceRecord.shift),
        )
        .order_by(AttendanceRecord.attendance_date.desc(), AttendanceRecord.check_in_at.desc())
    )

    if employee_ids:
        query = query.filter(AttendanceRecord.employee_id.in_(employee_ids))

    if status:
        query = query.filter(AttendanceRecord.status == status)

    if date_from:
        query = query.filter(AttendanceRecord.attendance_date >= date_from)

    if date_to:
        query = query.filter(AttendanceRecord.attendance_date <= date_to)

    total = query.count()
    rows = query.offset((page - 1) * page_size).limit(page_size).all()
    return rows, total


def list_recent_records(
    db: Session,
    *,
    employee_ids: list[int] | None = None,
    limit: int = 10,
) -> list[AttendanceRecord]:
    query = (
        db.query(AttendanceRecord)
        .options(
            joinedload(AttendanceRecord.employee),
            joinedload(AttendanceRecord.shift),
        )
        .order_by(AttendanceRecord.check_in_at.desc())
    )
    if employee_ids:
        query = query.filter(AttendanceRecord.employee_id.in_(employee_ids))
    return query.limit(limit).all()


def list_for_employee_and_month(
    db: Session,
    employee_id: int,
    date_from: date,
    date_to: date,
) -> list[AttendanceRecord]:
    return (
        db.query(AttendanceRecord)
        .filter(
            AttendanceRecord.employee_id == employee_id,
            AttendanceRecord.attendance_date >= date_from,
            AttendanceRecord.attendance_date <= date_to,
        )
        .options(joinedload(AttendanceRecord.shift))
        .all()
    )

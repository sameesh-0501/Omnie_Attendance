"""User roles DB operations."""

from datetime import datetime
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from domain.employee.model import Employee
from domain.roles.model import Role
from domain.user_roles.model import UserRole


def _lock_employee(db: Session, employee_id: int) -> Employee | None:
    return (
        db.query(Employee)
        .filter(Employee.id == employee_id)
        .with_for_update()
        .first()
    )


def _lock_role(db: Session, role_id: int) -> Role | None:
    return (
        db.query(Role)
        .filter(Role.id == role_id)
        .with_for_update()
        .first()
    )


def assign_role(
    db: Session,
    employee_id: int,
    role_id: int,
    effective_from: datetime | None = None,
    effective_to: datetime | None = None,
    commit: bool = True,
):
    employee = _lock_employee(db, employee_id)
    if not employee:
        raise ValueError("Employee not found")

    role = _lock_role(db, role_id)
    if not role:
        raise ValueError("Role not found")

    existing = (
        db.query(UserRole)
        .filter(
            UserRole.employee_id == employee_id,
            UserRole.role_id == role_id,
        )
        .with_for_update()
        .first()
    )

    if existing:
        return existing

    mapping = UserRole(
        employee_id=employee_id,
        role_id=role_id,
        effective_from=effective_from,
        effective_to=effective_to,
    )

    db.add(mapping)

    try:
        if commit:
            db.commit()
            db.refresh(mapping)
        else:
            db.flush()
    except IntegrityError as exc:
        db.rollback()
        existing = (
            db.query(UserRole)
            .filter(
                UserRole.employee_id == employee_id,
                UserRole.role_id == role_id,
            )
            .first()
        )
        if existing:
            return existing
        raise ValueError("User role already exists") from exc

    return mapping


def get_roles_by_employee(db: Session, employee_id: int):
    return (
        db.query(UserRole)
        .filter(UserRole.employee_id == employee_id)
        .all()
    )


def remove_role(db: Session, employee_id: int, role_id: int):
    mapping = (
        db.query(UserRole)
        .filter(
            UserRole.employee_id == employee_id,
            UserRole.role_id == role_id,
        )
        .with_for_update()
        .first()
    )

    if not mapping:
        return None

    db.delete(mapping)
    db.commit()
    return True

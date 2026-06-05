"""User roles DB operations."""

from datetime import datetime
from sqlalchemy.orm import Session

from domain.user_roles.model import UserRole


def assign_role(
    db: Session,
    employee_id: int,
    role_id: int,
    effective_from: datetime | None = None,
    effective_to: datetime | None = None,
    commit: bool = True,
):
    # prevent duplicate assignment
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

    mapping = UserRole(
        employee_id=employee_id,
        role_id=role_id,
        effective_from=effective_from,
        effective_to=effective_to,
    )

    db.add(mapping)

    if commit:
        db.commit()
        db.refresh(mapping)
    else:
        db.flush()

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
        .first()
    )

    if not mapping:
        return None

    db.delete(mapping)
    db.commit()
    return True
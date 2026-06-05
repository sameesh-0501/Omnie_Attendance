"""Role-Permission DB operations."""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from domain.permissions.model import Permission
from domain.role_permissions.model import RolePermission
from domain.roles.model import Role


def _lock_role(db: Session, role_id: int) -> Role | None:
    return (
        db.query(Role)
        .filter(Role.id == role_id)
        .with_for_update()
        .first()
    )


def _lock_permission(db: Session, permission_id: int) -> Permission | None:
    return (
        db.query(Permission)
        .filter(Permission.id == permission_id)
        .with_for_update()
        .first()
    )


def assign_permission(db: Session, role_id: int, permission_id: int):
    role = _lock_role(db, role_id)
    if not role:
        raise ValueError("Role not found")

    permission = _lock_permission(db, permission_id)
    if not permission:
        raise ValueError("Permission not found")

    existing = (
        db.query(RolePermission)
        .filter(
            RolePermission.role_id == role_id,
            RolePermission.permission_id == permission_id,
        )
        .with_for_update()
        .first()
    )

    if existing:
        return existing

    rp = RolePermission(role_id=role_id, permission_id=permission_id)
    db.add(rp)
    try:
        db.commit()
        db.refresh(rp)
        return rp
    except IntegrityError as exc:
        db.rollback()
        existing = (
            db.query(RolePermission)
            .filter(
                RolePermission.role_id == role_id,
                RolePermission.permission_id == permission_id,
            )
            .first()
        )
        if existing:
            return existing
        raise ValueError("Role permission already exists") from exc


def get_by_role(db: Session, role_id: int):
    return db.query(RolePermission).filter(
        RolePermission.role_id == role_id
    ).all()


def remove_permission(db: Session, role_id: int, permission_id: int):
    rp = (
        db.query(RolePermission)
        .filter(
            RolePermission.role_id == role_id,
            RolePermission.permission_id == permission_id,
        )
        .with_for_update()
        .first()
    )

    if not rp:
        return None

    db.delete(rp)
    db.commit()
    return True

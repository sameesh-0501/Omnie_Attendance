"""Role-Permission DB operations."""

from sqlalchemy.orm import Session
from domain.role_permissions.model import RolePermission


def assign_permission(db: Session, role_id: int, permission_id: int):
    existing = db.query(RolePermission).filter(
        RolePermission.role_id == role_id,
        RolePermission.permission_id == permission_id
    ).first()

    if existing:
        return existing

    rp = RolePermission(role_id=role_id, permission_id=permission_id)
    db.add(rp)
    db.commit()
    db.refresh(rp)
    return rp


def get_by_role(db: Session, role_id: int):
    return db.query(RolePermission).filter(
        RolePermission.role_id == role_id
    ).all()


def remove_permission(db: Session, role_id: int, permission_id: int):
    rp = db.query(RolePermission).filter(
        RolePermission.role_id == role_id,
        RolePermission.permission_id == permission_id
    ).first()

    if not rp:
        return None

    db.delete(rp)
    db.commit()
    return True
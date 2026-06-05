"""Role-Permission business logic."""

from sqlalchemy.orm import Session
from domain.role_permissions import service as rp_repo


def assign_permission(db: Session, role_id: int, permission_id: int):
    return rp_repo.assign_permission(db, role_id, permission_id)


def get_role_permissions(db: Session, role_id: int):
    return rp_repo.get_by_role(db, role_id)


def remove_permission(db: Session, role_id: int, permission_id: int):
    return rp_repo.remove_permission(db, role_id, permission_id)
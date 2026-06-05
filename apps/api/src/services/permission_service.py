"""Permission business logic."""

from sqlalchemy.orm import Session
from domain.permissions import service as perm_repo
from domain.permissions.schema import PermissionCreate, PermissionUpdate


def create_permission(db: Session, data: PermissionCreate):
    existing = perm_repo.get_by_name(db, data.name)
    if existing:
        raise ValueError("Permission already exists")

    return perm_repo.create_permission(db, data.model_dump())


def list_permissions(db: Session):
    return perm_repo.list_permissions(db)


def update_permission(db: Session, perm_id: int, data: PermissionUpdate):
    return perm_repo.update_permission(db, perm_id, data.model_dump(exclude_unset=True))


def delete_permission(db: Session, perm_id: int):
    return perm_repo.delete_permission(db, perm_id)
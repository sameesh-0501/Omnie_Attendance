"""Role business logic."""

from sqlalchemy.orm import Session
from domain.roles import service as role_repo
from domain.roles.schema import RoleCreate, RoleUpdate
from domain.user_roles.service import assign_role


def create_role(db: Session, data: RoleCreate):
    existing = role_repo.get_role_by_name(db, data.name)
    if existing:
        raise ValueError("Role already exists")

    return role_repo.create_role(db, data.model_dump())


def get_role(db: Session, role_id: int):
    return role_repo.get_role_by_id(db, role_id)


def list_roles(db: Session):
    return role_repo.list_roles(db)


def update_role(db: Session, role_id: int, data: RoleUpdate):
    return role_repo.update_role(
        db,
        role_id,
        data.model_dump(exclude_unset=True),
    )


def delete_role(db: Session, role_id: int):
    return role_repo.delete_role(db, role_id)


def assign_default_roles(db: Session, employee_id: int, commit: bool = True):
    default_role = role_repo.get_role_by_name(db, "employee")
    if not default_role:
        return None

    return assign_role(
        db,
        employee_id,
        default_role.id,
        commit=commit,
    )

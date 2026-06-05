"""Role database operations."""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from domain.roles.model import Role


def create_role(db: Session, data: dict):
    role = Role(**data)
    db.add(role)
    try:
        db.commit()
        db.refresh(role)
        return role
    except IntegrityError as exc:
        db.rollback()
        raise ValueError("Role already exists") from exc


def get_role_by_id(db: Session, role_id: int):
    return db.query(Role).filter(Role.id == role_id).first()


def get_role_by_name(db: Session, name: str):
    return db.query(Role).filter(Role.name == name).first()


def list_roles(db: Session):
    return db.query(Role).all()


def update_role(db: Session, role_id: int, data: dict):
    role = get_role_by_id(db, role_id)
    if not role:
        return None

    if "name" in data:
        existing = (
            db.query(Role)
            .filter(Role.name == data["name"], Role.id != role_id)
            .first()
        )
        if existing:
            raise ValueError("Role already exists")

    for key, value in data.items():
        setattr(role, key, value)

    try:
        db.commit()
        db.refresh(role)
        return role
    except IntegrityError as exc:
        db.rollback()
        raise ValueError("Role already exists") from exc


def delete_role(db: Session, role_id: int):
    role = get_role_by_id(db, role_id)
    if not role:
        return None

    db.delete(role)
    db.commit()
    return True

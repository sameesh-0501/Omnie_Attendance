"""Permission DB operations."""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from domain.permissions.model import Permission


def create_permission(db: Session, data: dict):
    perm = Permission(**data)
    db.add(perm)
    try:
        db.commit()
        db.refresh(perm)
        return perm
    except IntegrityError as exc:
        db.rollback()
        raise ValueError("Permission already exists") from exc


def get_by_id(db: Session, perm_id: int):
    return db.query(Permission).filter(Permission.id == perm_id).first()


def get_by_name(db: Session, name: str):
    return db.query(Permission).filter(Permission.name == name).first()


def list_permissions(db: Session):
    return db.query(Permission).all()


def update_permission(db: Session, perm_id: int, data: dict):
    perm = get_by_id(db, perm_id)
    if not perm:
        return None

    if "name" in data:
        existing = (
            db.query(Permission)
            .filter(Permission.name == data["name"], Permission.id != perm_id)
            .first()
        )
        if existing:
            raise ValueError("Permission already exists")

    for k, v in data.items():
        setattr(perm, k, v)

    try:
        db.commit()
        db.refresh(perm)
        return perm
    except IntegrityError as exc:
        db.rollback()
        raise ValueError("Permission already exists") from exc


def delete_permission(db: Session, perm_id: int):
    perm = get_by_id(db, perm_id)
    if not perm:
        return None

    db.delete(perm)
    db.commit()
    return True

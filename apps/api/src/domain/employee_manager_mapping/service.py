"""Employee Manager Mapping business logic."""

from sqlalchemy.orm import Session
from domain.employee_manager_mapping.model import EmployeeManagerMapping


def get_by_id(db: Session, mapping_id: int):
    return (
        db.query(EmployeeManagerMapping)
        .filter(EmployeeManagerMapping.id == mapping_id)
        .first()
    )


def get_active_mapping(db: Session, employee_id: int):
    return (
        db.query(EmployeeManagerMapping)
        .filter(
            EmployeeManagerMapping.employee_id == employee_id,
            EmployeeManagerMapping.effective_to.is_(None)
        )
        .first()
    )


def create_mapping(db: Session, data: dict):
    mapping = EmployeeManagerMapping(**data)
    db.add(mapping)
    db.commit()
    db.refresh(mapping)
    return mapping


def list_mappings(db: Session):
    return db.query(EmployeeManagerMapping).all()


def update_mapping(db: Session, mapping_id: int, data: dict):
    mapping = get_by_id(db, mapping_id)
    if not mapping:
        return None

    for key, value in data.items():
        setattr(mapping, key, value)

    db.commit()
    db.refresh(mapping)
    return mapping


def delete_mapping(db: Session, mapping_id: int):
    mapping = get_by_id(db, mapping_id)
    if not mapping:
        return None

    db.delete(mapping)
    db.commit()
    return mapping
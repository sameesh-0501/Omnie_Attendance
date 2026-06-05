# app/domain/department/service.py
"""Department database queries."""

from sqlalchemy.orm import Session

from domain.department.model import Department


def get_by_id(db: Session, department_id: int):
    return db.query(Department).filter(Department.id == department_id).first()


def get_by_name(db: Session, name: str):
    return db.query(Department).filter(Department.name == name).first()


def create_department(db: Session, department_data: dict):
    new_department = Department(**department_data)
    db.add(new_department)
    db.commit()
    db.refresh(new_department)
    return new_department


def list_departments(db: Session):
    return db.query(Department).all()


def update_department(db: Session, department_id: int, update_data: dict):
    department = get_by_id(db, department_id)
    if not department:
        return None

    for key, value in update_data.items():
        setattr(department, key, value)

    db.commit()
    db.refresh(department)
    return department


def delete_department(db: Session, department_id: int):
    department = get_by_id(db, department_id)
    if not department:
        return None

    db.delete(department)
    db.commit()
    return department


def has_department_manager_reference(db: Session, manager_id: int):
    return (
        db.query(Department).filter(Department.manager_id == manager_id).first()
        is not None
    )

# app/domain/designation/service.py
"""Designation business logic."""
from sqlalchemy.orm import Session

from domain.designation.model import Designation


def get_by_id(db: Session, designation_id: int):
    return (db.query(Designation).filter(Designation.id == designation_id).first())


def get_by_name(db: Session, name: str):
    return (db.query(Designation).filter(Designation.name == name).first())


def create_designation(db: Session, designation_data: dict):
    designation = Designation(**designation_data)
    db.add(designation)
    db.commit()
    db.refresh(designation)
    return designation


def list_designations(db: Session):
    return db.query(Designation).all()


def update_designation(db: Session, designation_id: int, update_data: dict):
    designation = get_by_id(db, designation_id)
    if not designation:
        return None
    for key, value in update_data.items():
        setattr(designation, key, value)
    db.commit()
    db.refresh(designation)
    return designation


def delete_designation(db: Session, designation_id: int):
    designation = get_by_id(db, designation_id)
    if not designation:
        return None
    db.delete(designation)
    db.commit()
    return designation
# app/services/designation_service.py
"""Designation business logic."""

from domain.designation.service import (
    create_designation,
    delete_designation,
    get_by_id,
    get_by_name,
    list_designations,
    update_designation,
)


def create_new_designation(db, designation_data,):
    existing = get_by_name(db, designation_data.name,)
    if existing:
        return None
    return create_designation(db, designation_data.model_dump(),)


def get_all_designations(db):
    return list_designations(db)


def get_designation(db, designation_id: int,):
    return get_by_id(db, designation_id)


def update_existing_designation(db, designation_id: int, update_data,):
    return update_designation(db,
        designation_id,
        update_data.model_dump(
            exclude_unset=True
        ),
    )


def delete_existing_designation(db, designation_id: int,):
    return delete_designation(db, designation_id,)


def get_employee_designation(db, employee,):
    if not employee.designation_id:
        return None
    return get_by_id(db, employee.designation_id,)
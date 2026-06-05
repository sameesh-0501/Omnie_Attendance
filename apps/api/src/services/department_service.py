# app/services/department_service.py
"""Department business logic."""

from domain.department.service import (
    create_department,
    delete_department,
    get_by_id,
    get_by_name,
    list_departments,
    update_department,
)
from domain.employee.service import (
    get_by_id as get_employee_by_id,
    has_employees_in_department,
)


def create_new_department(db, department_data):
    existing_department = get_by_name(db, department_data.name)
    if existing_department:
        return None

    manager_id = department_data.manager_id
    if manager_id is not None:
        manager = get_employee_by_id(db, manager_id)
        if not manager:
            raise ValueError("Manager does not exist")

    return create_department(db, department_data.model_dump())


def get_all_departments(db):
    return list_departments(db)


def get_department(db, department_id: int):
    return get_by_id(db, department_id)


def update_existing_department(db, department_id: int, update_data):
    department_dict = update_data.model_dump(exclude_unset=True)

    if "manager_id" in department_dict:
        manager_id = department_dict["manager_id"]
        if manager_id in (0, None):
            department_dict["manager_id"] = None
        else:
            manager = get_employee_by_id(db, manager_id)
            if not manager:
                raise ValueError("Manager does not exist")

    return update_department(db, department_id, department_dict)


def delete_existing_department(db, department_id: int):
    department = get_by_id(db, department_id)
    if not department:
        return None

    if has_employees_in_department(db, department_id):
        raise ValueError("Department has employees assigned and cannot be deleted")

    return delete_department(db, department_id)

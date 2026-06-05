# app/services/employee_service.py
"""Employee business logic."""

from hashlib import pbkdf2_hmac
from secrets import token_bytes

from sqlalchemy.exc import IntegrityError

from domain.department.service import get_by_id as get_department_by_id
from domain.department.service import has_department_manager_reference
from domain.designation.service import get_by_id as get_designation_by_id
from domain.employee.service import (
    create_employee,
    delete_employee,
    get_by_email,
    get_by_employee_code,
    get_by_id,
    has_manager_references,
    list_all,
    update_employee,
)
from services.role_service import assign_default_roles


def _hash_password(password: str) -> str:
    salt = token_bytes(16)
    derived_key = pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120_000)
    return "pbkdf2_sha256$120000$%s$%s" % (
        salt.hex(),
        derived_key.hex(),
    )


def _normalize_optional_id(value):
    if value in (None, 0):
        return None
    return value


def create_new_employee(db, employee_data):
    existing_employee = get_by_email(db, employee_data.email)
    if existing_employee:
        return None

    existing_employee_code = get_by_employee_code(db, employee_data.employee_code)
    if existing_employee_code:
        raise ValueError("Employee with this employee code already exists")

    try:
        hashed_password = _hash_password(employee_data.password)
        employee_dict = employee_data.model_dump()
        employee_dict["department_id"] = _normalize_optional_id(
            employee_dict.get("department_id")
        )
        employee_dict["manager_id"] = _normalize_optional_id(
            employee_dict.get("manager_id")
        )

        if employee_dict["department_id"] is not None:
            department = get_department_by_id(db, employee_dict["department_id"])
            if not department:
                raise ValueError("Department does not exist")

        if employee_dict["designation_id"] is not None:
            designation = get_designation_by_id(db, employee_dict["designation_id"])
            if not designation:
                raise ValueError("Designation does not exist")

        if employee_dict["manager_id"] is not None:
            manager = get_by_id(db, employee_dict["manager_id"])
            if not manager:
                raise ValueError("Manager does not exist")

        employee_dict["password_hash"] = hashed_password
        del employee_dict["password"]

        employee = create_employee(db, employee_dict, commit=False)
        assign_default_roles(db, employee.id, commit=False)

        db.commit()
        db.refresh(employee)
        return employee
    except IntegrityError as exc:
        db.rollback()
        raise ValueError("Employee already exists") from exc
    except Exception:
        db.rollback()
        raise


def get_all_employees(db):
    return list_all(db)


def get_employee(db, employee_code: str):
    return get_by_employee_code(db, employee_code)


def update_existing_employee(db, employee_code: str, update_data):
    employee = get_by_employee_code(db, employee_code)
    if not employee:
        return None

    employee_dict = update_data.model_dump(exclude_unset=True)

    if "email" in employee_dict:
        existing_employee = get_by_email(db, employee_dict["email"])
        if existing_employee and existing_employee.employee_code != employee_code:
            raise ValueError("Employee with this email already exists")

    if "employee_code" in employee_dict:
        existing_employee = get_by_employee_code(db, employee_dict["employee_code"])
        if existing_employee and existing_employee.employee_code != employee_code:
            raise ValueError("Employee with this employee code already exists")

    if "password" in employee_dict:
        employee_dict["password_hash"] = _hash_password(employee_dict["password"])
        del employee_dict["password"]

    if "department_id" in employee_dict:
        employee_dict["department_id"] = _normalize_optional_id(
            employee_dict.get("department_id")
        )
        if employee_dict["department_id"] is not None:
            department = get_department_by_id(db, employee_dict["department_id"])
            if not department:
                raise ValueError("Department does not exist")

    if "designation_id" in employee_dict:
        employee_dict["designation_id"] = _normalize_optional_id(
            employee_dict.get("designation_id")
        )
        if employee_dict["designation_id"] is not None:
            designation = get_designation_by_id(db, employee_dict["designation_id"])
            if not designation:
                raise ValueError("Designation does not exist")

    if "manager_id" in employee_dict:
        employee_dict["manager_id"] = _normalize_optional_id(
            employee_dict.get("manager_id")
        )
        if employee_dict["manager_id"] is not None:
            manager = get_by_id(db, employee_dict["manager_id"])
            if not manager:
                raise ValueError("Manager does not exist")
            if manager.employee_code == employee_code:
                raise ValueError("Employee cannot be their own manager")

    try:
        return update_employee(db, employee_code, employee_dict)
    except IntegrityError as exc:
        db.rollback()
        raise ValueError("Employee already exists") from exc


def delete_existing_employee(db, employee_code: str):
    employee = get_by_employee_code(db, employee_code)
    if not employee:
        return None

    if has_manager_references(db, employee.id):
        raise ValueError("Employee is assigned as a manager and cannot be deleted")

    if has_department_manager_reference(db, employee.id):
        raise ValueError(
            "Employee is assigned as a department manager and cannot be deleted"
        )

    return delete_employee(db, employee_code)

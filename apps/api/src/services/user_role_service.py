"""Business logic for user roles."""

from domain.user_roles.service import (
    assign_role,
    get_roles_by_employee,
    remove_role,
)


def assign_user_role(db, employee_id: int, role_id: int):
    return assign_role(db, employee_id, role_id)


def get_user_roles(db, employee_id: int):
    return get_roles_by_employee(db, employee_id)


def revoke_user_role(db, employee_id: int, role_id: int):
    return remove_role(db, employee_id, role_id)
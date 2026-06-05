"""create employee rbac and org tables

Revision ID: 2d7c1e1d8b9f
Revises: 6413d3275fb7
Create Date: 2026-06-05 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "2d7c1e1d8b9f"
down_revision: Union[str, Sequence[str], None] = "6413d3275fb7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "employees",
        "full_name",
        existing_type=sa.String(length=120),
        type_=sa.String(length=100),
        existing_nullable=False,
    )
    op.alter_column(
        "employees",
        "email",
        existing_type=sa.String(length=255),
        nullable=False,
    )
    op.add_column(
        "employees",
        sa.Column("department_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "employees",
        sa.Column("manager_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "employees",
        sa.Column("designation_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "employees",
        sa.Column("date_of_joining", sa.Date(), nullable=True),
    )
    op.add_column(
        "employees",
        sa.Column("status", sa.String(length=50), nullable=True),
    )
    op.add_column(
        "employees",
        sa.Column(
            "created_at",
            sa.DateTime(),
            nullable=True,
        ),
    )
    op.add_column(
        "employees",
        sa.Column(
            "updated_at",
            sa.DateTime(),
            nullable=True,
        ),
    )
    op.create_index(
        op.f("ix_employees_email"),
        "employees",
        ["email"],
        unique=True,
    )

    op.create_table(
        "departments",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("description", sa.String(length=255), nullable=True),
        sa.Column("manager_id", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )

    op.create_table(
        "designations",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("description", sa.String(length=100), nullable=True),
        sa.Column("level", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )

    op.create_table(
        "permissions",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("description", sa.String(length=255), nullable=True),
        sa.Column("module", sa.String(length=100), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )

    op.create_table(
        "roles",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.Column("description", sa.String(length=255), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )

    op.create_table(
        "employee_manager_mapping",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("employee_id", sa.Integer(), nullable=False),
        sa.Column("manager_id", sa.Integer(), nullable=False),
        sa.Column("effective_from", sa.DateTime(), nullable=False),
        sa.Column("effective_to", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "role_permissions",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("role_id", sa.Integer(), nullable=False),
        sa.Column("permission_id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "user_roles",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("employee_id", sa.Integer(), nullable=False),
        sa.Column("role_id", sa.Integer(), nullable=False),
        sa.Column("effective_from", sa.DateTime(), nullable=True),
        sa.Column("effective_to", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_foreign_key(
        "fk_employees_department_id_departments",
        "employees",
        "departments",
        ["department_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_employees_manager_id_employees",
        "employees",
        "employees",
        ["manager_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_employees_designation_id_designations",
        "employees",
        "designations",
        ["designation_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_departments_manager_id_employees",
        "departments",
        "employees",
        ["manager_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_employee_manager_mapping_employee_id_employees",
        "employee_manager_mapping",
        "employees",
        ["employee_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_employee_manager_mapping_manager_id_employees",
        "employee_manager_mapping",
        "employees",
        ["manager_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_role_permissions_role_id_roles",
        "role_permissions",
        "roles",
        ["role_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_role_permissions_permission_id_permissions",
        "role_permissions",
        "permissions",
        ["permission_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_user_roles_employee_id_employees",
        "user_roles",
        "employees",
        ["employee_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_user_roles_role_id_roles",
        "user_roles",
        "roles",
        ["role_id"],
        ["id"],
    )

    op.create_index(
        op.f("ix_employee_manager_mapping_employee_id"),
        "employee_manager_mapping",
        ["employee_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_employee_manager_mapping_manager_id"),
        "employee_manager_mapping",
        ["manager_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_permissions_name"),
        "permissions",
        ["name"],
        unique=True,
    )
    op.create_index(
        op.f("ix_permissions_module"),
        "permissions",
        ["module"],
        unique=False,
    )
    op.create_index(
        op.f("ix_roles_name"),
        "roles",
        ["name"],
        unique=True,
    )
    op.create_index(
        op.f("ix_user_roles_employee_id"),
        "user_roles",
        ["employee_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_user_roles_role_id"),
        "user_roles",
        ["role_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_role_permissions_role_id"),
        "role_permissions",
        ["role_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_role_permissions_permission_id"),
        "role_permissions",
        ["permission_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_role_permissions_permission_id"), table_name="role_permissions")
    op.drop_index(op.f("ix_role_permissions_role_id"), table_name="role_permissions")
    op.drop_index(op.f("ix_user_roles_role_id"), table_name="user_roles")
    op.drop_index(op.f("ix_user_roles_employee_id"), table_name="user_roles")
    op.drop_index(op.f("ix_roles_name"), table_name="roles")
    op.drop_index(op.f("ix_permissions_module"), table_name="permissions")
    op.drop_index(op.f("ix_permissions_name"), table_name="permissions")
    op.drop_index(
        op.f("ix_employee_manager_mapping_manager_id"),
        table_name="employee_manager_mapping",
    )
    op.drop_index(
        op.f("ix_employee_manager_mapping_employee_id"),
        table_name="employee_manager_mapping",
    )

    op.drop_constraint(
        "fk_user_roles_role_id_roles",
        "user_roles",
        type_="foreignkey",
    )
    op.drop_constraint(
        "fk_user_roles_employee_id_employees",
        "user_roles",
        type_="foreignkey",
    )
    op.drop_constraint(
        "fk_role_permissions_permission_id_permissions",
        "role_permissions",
        type_="foreignkey",
    )
    op.drop_constraint(
        "fk_role_permissions_role_id_roles",
        "role_permissions",
        type_="foreignkey",
    )
    op.drop_constraint(
        "fk_employee_manager_mapping_manager_id_employees",
        "employee_manager_mapping",
        type_="foreignkey",
    )
    op.drop_constraint(
        "fk_employee_manager_mapping_employee_id_employees",
        "employee_manager_mapping",
        type_="foreignkey",
    )
    op.drop_constraint(
        "fk_departments_manager_id_employees",
        "departments",
        type_="foreignkey",
    )
    op.drop_constraint(
        "fk_employees_designation_id_designations",
        "employees",
        type_="foreignkey",
    )
    op.drop_constraint(
        "fk_employees_manager_id_employees",
        "employees",
        type_="foreignkey",
    )
    op.drop_constraint(
        "fk_employees_department_id_departments",
        "employees",
        type_="foreignkey",
    )

    op.drop_table("user_roles")
    op.drop_table("role_permissions")
    op.drop_table("employee_manager_mapping")
    op.drop_table("roles")
    op.drop_table("permissions")
    op.drop_table("designations")
    op.drop_table("departments")

    op.drop_index(op.f("ix_employees_email"), table_name="employees")
    op.drop_column("employees", "updated_at")
    op.drop_column("employees", "created_at")
    op.drop_column("employees", "status")
    op.drop_column("employees", "date_of_joining")
    op.drop_column("employees", "designation_id")
    op.drop_column("employees", "manager_id")
    op.drop_column("employees", "department_id")
    op.alter_column(
        "employees",
        "email",
        existing_type=sa.String(length=255),
        nullable=True,
    )
    op.alter_column(
        "employees",
        "full_name",
        existing_type=sa.String(length=100),
        type_=sa.String(length=120),
        existing_nullable=False,
    )

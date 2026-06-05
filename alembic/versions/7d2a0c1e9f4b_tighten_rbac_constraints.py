"""tighten rbac constraints

Revision ID: 7d2a0c1e9f4b
Revises: 2d7c1e1d8b9f
Create Date: 2026-06-05 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = "7d2a0c1e9f4b"
down_revision: Union[str, Sequence[str], None] = "2d7c1e1d8b9f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint(
        "fk_role_permissions_role_id_roles",
        "role_permissions",
        type_="foreignkey",
    )
    op.drop_constraint(
        "fk_role_permissions_permission_id_permissions",
        "role_permissions",
        type_="foreignkey",
    )
    op.drop_constraint(
        "fk_user_roles_employee_id_employees",
        "user_roles",
        type_="foreignkey",
    )
    op.drop_constraint(
        "fk_user_roles_role_id_roles",
        "user_roles",
        type_="foreignkey",
    )

    op.create_foreign_key(
        "fk_role_permissions_role_id_roles",
        "role_permissions",
        "roles",
        ["role_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "fk_role_permissions_permission_id_permissions",
        "role_permissions",
        "permissions",
        ["permission_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "fk_user_roles_employee_id_employees",
        "user_roles",
        "employees",
        ["employee_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "fk_user_roles_role_id_roles",
        "user_roles",
        "roles",
        ["role_id"],
        ["id"],
        ondelete="CASCADE",
    )

    op.create_unique_constraint(
        "uq_role_permissions_role_id_permission_id",
        "role_permissions",
        ["role_id", "permission_id"],
    )
    op.create_unique_constraint(
        "uq_user_roles_employee_id_role_id",
        "user_roles",
        ["employee_id", "role_id"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_user_roles_employee_id_role_id",
        "user_roles",
        type_="unique",
    )
    op.drop_constraint(
        "uq_role_permissions_role_id_permission_id",
        "role_permissions",
        type_="unique",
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

    op.create_foreign_key(
        "fk_user_roles_role_id_roles",
        "user_roles",
        "roles",
        ["role_id"],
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
        "fk_role_permissions_permission_id_permissions",
        "role_permissions",
        "permissions",
        ["permission_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_role_permissions_role_id_roles",
        "role_permissions",
        "roles",
        ["role_id"],
        ["id"],
    )

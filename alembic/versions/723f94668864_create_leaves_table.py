from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mssql

revision: str = '723f94668864'
down_revision: Union[str, Sequence[str], None] = '9d3a0bb8d2a4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column('attendance_records', 'created_at',
               existing_type=sa.DATETIME(),
               type_=sa.DateTime(timezone=True),
               nullable=False)
    op.alter_column('attendance_records', 'updated_at',
               existing_type=sa.DATETIME(),
               type_=sa.DateTime(timezone=True),
               nullable=False)
    op.drop_index(op.f('ix_attendance_records_employee_id_attendance_date'), table_name='attendance_records')
    op.alter_column('attendance_regularizations', 'created_at',
               existing_type=mssql.DATETIMEOFFSET(),
               nullable=False)
    op.alter_column('attendance_regularizations', 'updated_at',
               existing_type=mssql.DATETIMEOFFSET(),
               nullable=False)
    op.create_index(op.f('ix_departments_id'), 'departments', ['id'], unique=False)
    op.create_index(op.f('ix_designations_id'), 'designations', ['id'], unique=False)
    op.create_index(op.f('ix_employee_manager_mapping_id'), 'employee_manager_mapping', ['id'], unique=False)
    op.alter_column('employees', 'employee_code',
               existing_type=sa.VARCHAR(length=50, collation='SQL_Latin1_General_CP1_CI_AS'),
               nullable=True)
    op.execute('DROP INDEX ix_employees_email ON employees')
    op.execute('ALTER TABLE employees ALTER COLUMN email VARCHAR(100) NOT NULL')
    op.execute('CREATE UNIQUE INDEX ix_employees_email ON employees (email)')
    op.create_index(op.f('ix_employees_id'), 'employees', ['id'], unique=False)
    op.create_index(op.f('ix_permissions_id'), 'permissions', ['id'], unique=False)
    op.create_index(op.f('ix_role_permissions_id'), 'role_permissions', ['id'], unique=False)
    op.create_index(op.f('ix_roles_id'), 'roles', ['id'], unique=False)
    op.execute('DROP INDEX ix_shifts_created_by ON shifts')
    op.execute('ALTER TABLE shifts ALTER COLUMN created_by INTEGER NOT NULL')
    op.execute('CREATE INDEX ix_shifts_created_by ON shifts (created_by)')
    op.execute('ALTER TABLE shifts ALTER COLUMN created_at DATE NOT NULL')

    op.create_index(op.f('ix_user_roles_id'), 'user_roles', ['id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_user_roles_id'), table_name='user_roles')
    op.execute('DROP INDEX ix_shifts_created_by ON shifts')
    op.execute('ALTER TABLE shifts ALTER COLUMN created_by INTEGER NULL')
    op.execute('CREATE INDEX ix_shifts_created_by ON shifts (created_by)')
    op.execute('ALTER TABLE shifts ALTER COLUMN created_at DATE NULL')
    
    op.drop_index(op.f('ix_roles_id'), table_name='roles')
    op.drop_index(op.f('ix_role_permissions_id'), table_name='role_permissions')
    op.drop_index(op.f('ix_permissions_id'), table_name='permissions')
    op.drop_index(op.f('ix_employees_id'), table_name='employees')
    op.execute('DROP INDEX ix_employees_email ON employees')
    op.execute('ALTER TABLE employees ALTER COLUMN email VARCHAR(255) NOT NULL')
    op.execute('CREATE UNIQUE INDEX ix_employees_email ON employees (email)')
    op.alter_column('employees', 'employee_code',
               existing_type=sa.VARCHAR(length=50, collation='SQL_Latin1_General_CP1_CI_AS'),
               nullable=False)
    op.drop_index(op.f('ix_employee_manager_mapping_id'), table_name='employee_manager_mapping')
    op.drop_index(op.f('ix_designations_id'), table_name='designations')
    op.drop_index(op.f('ix_departments_id'), table_name='departments')
    op.alter_column('attendance_regularizations', 'updated_at',
               existing_type=mssql.DATETIMEOFFSET(),
               nullable=True)
    op.alter_column('attendance_regularizations', 'created_at',
               existing_type=mssql.DATETIMEOFFSET(),
               nullable=True)
    op.create_index(op.f('ix_attendance_records_employee_id_attendance_date'), 'attendance_records', ['employee_id', 'attendance_date'], unique=False)
    op.alter_column('attendance_records', 'updated_at',
               existing_type=sa.DateTime(timezone=True),
               type_=sa.DATETIME(),
               nullable=True)
    op.alter_column('attendance_records', 'created_at',
               existing_type=sa.DateTime(timezone=True),
               type_=sa.DATETIME(),
               nullable=True)
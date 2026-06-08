"""create leaves table

Revision ID: 723f94668864
Revises: 9d3a0bb8d2a4
Create Date: 2026-06-08 14:54:10.774051

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mssql

revision: str = '723f94668864'
down_revision: Union[str, Sequence[str], None] = '9d3a0bb8d2a4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # attendance_records
    op.alter_column('attendance_records', 'created_at',
               existing_type=sa.DATETIME(),
               type_=sa.DateTime(timezone=True),
               nullable=False)
    op.alter_column('attendance_records', 'updated_at',
               existing_type=sa.DATETIME(),
               type_=sa.DateTime(timezone=True),
               nullable=False)
    op.execute("IF EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_attendance_records_employee_id_attendance_date' AND object_id=OBJECT_ID('attendance_records')) DROP INDEX ix_attendance_records_employee_id_attendance_date ON attendance_records")

    # attendance_regularizations
    op.alter_column('attendance_regularizations', 'created_at',
               existing_type=mssql.DATETIMEOFFSET(),
               nullable=False)
    op.alter_column('attendance_regularizations', 'updated_at',
               existing_type=mssql.DATETIMEOFFSET(),
               nullable=False)

    # departments
    op.execute("IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_departments_id' AND object_id=OBJECT_ID('departments')) CREATE INDEX ix_departments_id ON departments (id)")

    # designations
    op.execute("IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_designations_id' AND object_id=OBJECT_ID('designations')) CREATE INDEX ix_designations_id ON designations (id)")

    # employee_manager_mapping
    op.execute("IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_employee_manager_mapping_id' AND object_id=OBJECT_ID('employee_manager_mapping')) CREATE INDEX ix_employee_manager_mapping_id ON employee_manager_mapping (id)")

    # employees - employee_code
    op.execute("IF EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_employees_employee_code' AND object_id=OBJECT_ID('employees')) DROP INDEX ix_employees_employee_code ON employees")
    op.execute("ALTER TABLE employees ALTER COLUMN employee_code VARCHAR(50) NULL")
    op.execute("IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_employees_employee_code' AND object_id=OBJECT_ID('employees')) CREATE UNIQUE INDEX ix_employees_employee_code ON employees (employee_code)")

    # employees - email
    op.execute("IF EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_employees_email' AND object_id=OBJECT_ID('employees')) DROP INDEX ix_employees_email ON employees")
    op.execute("ALTER TABLE employees ALTER COLUMN email VARCHAR(100) NOT NULL")
    op.execute("IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_employees_email' AND object_id=OBJECT_ID('employees')) CREATE UNIQUE INDEX ix_employees_email ON employees (email)")

    # employees - id index
    op.execute("IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_employees_id' AND object_id=OBJECT_ID('employees')) CREATE INDEX ix_employees_id ON employees (id)")

    # permissions
    op.execute("IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_permissions_id' AND object_id=OBJECT_ID('permissions')) CREATE INDEX ix_permissions_id ON permissions (id)")

    # role_permissions
    op.execute("IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_role_permissions_id' AND object_id=OBJECT_ID('role_permissions')) CREATE INDEX ix_role_permissions_id ON role_permissions (id)")

    # roles
    op.execute("IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_roles_id' AND object_id=OBJECT_ID('roles')) CREATE INDEX ix_roles_id ON roles (id)")

    # shifts
    op.execute("IF EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_shifts_created_by' AND object_id=OBJECT_ID('shifts')) DROP INDEX ix_shifts_created_by ON shifts")
    op.execute("ALTER TABLE shifts ALTER COLUMN created_by INTEGER NOT NULL")
    op.execute("IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_shifts_created_by' AND object_id=OBJECT_ID('shifts')) CREATE INDEX ix_shifts_created_by ON shifts (created_by)")
    op.execute("ALTER TABLE shifts ALTER COLUMN created_at DATE NOT NULL")

    # user_roles
    op.execute("IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_user_roles_id' AND object_id=OBJECT_ID('user_roles')) CREATE INDEX ix_user_roles_id ON user_roles (id)")

    # leave_types table
    op.execute("""
        IF NOT EXISTS (SELECT 1 FROM sys.tables WHERE name='leave_types')
        CREATE TABLE leave_types (
            id INT IDENTITY(1,1) PRIMARY KEY,
            name VARCHAR(100) NOT NULL UNIQUE,
            max_days_per_year INT NOT NULL,
            is_paid BIT DEFAULT 1,
            description VARCHAR(255) NULL,
            created_at DATETIME NULL
        )
    """)
    op.execute("IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_leave_types_id' AND object_id=OBJECT_ID('leave_types')) CREATE INDEX ix_leave_types_id ON leave_types (id)")

    # leave_requests table
    op.execute("""
        IF NOT EXISTS (SELECT 1 FROM sys.tables WHERE name='leave_requests')
        CREATE TABLE leave_requests (
            id INT IDENTITY(1,1) PRIMARY KEY,
            employee_id INT NOT NULL REFERENCES employees(id),
            leave_type_id INT NOT NULL REFERENCES leave_types(id),
            start_date DATE NOT NULL,
            end_date DATE NOT NULL,
            total_days INT NOT NULL,
            reason VARCHAR(255) NOT NULL,
            status VARCHAR(20) NOT NULL DEFAULT 'pending',
            approved_by INT NULL REFERENCES employees(id),
            rejection_reason VARCHAR(255) NULL,
            applied_at DATETIME NULL,
            reviewed_at DATETIME NULL
        )
    """)
    op.execute("IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_leave_requests_id' AND object_id=OBJECT_ID('leave_requests')) CREATE INDEX ix_leave_requests_id ON leave_requests (id)")


def downgrade() -> None:
    op.execute("IF EXISTS (SELECT 1 FROM sys.tables WHERE name='leave_requests') DROP TABLE leave_requests")
    op.execute("IF EXISTS (SELECT 1 FROM sys.tables WHERE name='leave_types') DROP TABLE leave_types")
    
    op.execute("IF EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_user_roles_id' AND object_id=OBJECT_ID('user_roles')) DROP INDEX ix_user_roles_id ON user_roles")

    op.execute("IF EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_shifts_created_by' AND object_id=OBJECT_ID('shifts')) DROP INDEX ix_shifts_created_by ON shifts")
    op.execute("ALTER TABLE shifts ALTER COLUMN created_by INTEGER NULL")
    op.execute("IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_shifts_created_by' AND object_id=OBJECT_ID('shifts')) CREATE INDEX ix_shifts_created_by ON shifts (created_by)")
    op.execute("ALTER TABLE shifts ALTER COLUMN created_at DATE NULL")

    op.execute("IF EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_roles_id' AND object_id=OBJECT_ID('roles')) DROP INDEX ix_roles_id ON roles")
    op.execute("IF EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_role_permissions_id' AND object_id=OBJECT_ID('role_permissions')) DROP INDEX ix_role_permissions_id ON role_permissions")
    op.execute("IF EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_permissions_id' AND object_id=OBJECT_ID('permissions')) DROP INDEX ix_permissions_id ON permissions")
    op.execute("IF EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_employees_id' AND object_id=OBJECT_ID('employees')) DROP INDEX ix_employees_id ON employees")

    op.execute("IF EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_employees_email' AND object_id=OBJECT_ID('employees')) DROP INDEX ix_employees_email ON employees")
    op.execute("ALTER TABLE employees ALTER COLUMN email VARCHAR(255) NOT NULL")
    op.execute("IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_employees_email' AND object_id=OBJECT_ID('employees')) CREATE UNIQUE INDEX ix_employees_email ON employees (email)")

    op.execute("IF EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_employees_employee_code' AND object_id=OBJECT_ID('employees')) DROP INDEX ix_employees_employee_code ON employees")
    op.execute("ALTER TABLE employees ALTER COLUMN employee_code VARCHAR(50) NOT NULL")
    op.execute("IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_employees_employee_code' AND object_id=OBJECT_ID('employees')) CREATE UNIQUE INDEX ix_employees_employee_code ON employees (employee_code)")

    op.execute("IF EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_employee_manager_mapping_id' AND object_id=OBJECT_ID('employee_manager_mapping')) DROP INDEX ix_employee_manager_mapping_id ON employee_manager_mapping")
    op.execute("IF EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_designations_id' AND object_id=OBJECT_ID('designations')) DROP INDEX ix_designations_id ON designations")
    op.execute("IF EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_departments_id' AND object_id=OBJECT_ID('departments')) DROP INDEX ix_departments_id ON departments")

    op.alter_column('attendance_regularizations', 'updated_at',
               existing_type=mssql.DATETIMEOFFSET(),
               nullable=True)
    op.alter_column('attendance_regularizations', 'created_at',
               existing_type=mssql.DATETIMEOFFSET(),
               nullable=True)
    op.execute("IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_attendance_records_employee_id_attendance_date' AND object_id=OBJECT_ID('attendance_records')) CREATE INDEX ix_attendance_records_employee_id_attendance_date ON attendance_records (employee_id, attendance_date)")
    op.alter_column('attendance_records', 'updated_at',
               existing_type=sa.DateTime(timezone=True),
               type_=sa.DATETIME(),
               nullable=True)
    op.alter_column('attendance_records', 'created_at',
               existing_type=sa.DateTime(timezone=True),
               type_=sa.DATETIME(),
               nullable=True)
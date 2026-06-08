"""merge attendance heads and add attendance regularization support

Revision ID: 9d3a0bb8d2a4
Revises: 55a31cad9063, 7d2a0c1e9f4b
Create Date: 2026-06-08 00:00:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "9d3a0bb8d2a4"
down_revision: Union[str, Sequence[str], None] = ("55a31cad9063", "7d2a0c1e9f4b")
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "attendance_records",
        sa.Column("attendance_date", sa.Date(), nullable=False),
    )
    op.add_column(
        "attendance_records",
        sa.Column("work_mode", sa.String(length=20), nullable=False, server_default="office"),
    )
    op.add_column(
        "attendance_records",
        sa.Column("check_in_source", sa.String(length=20), nullable=False, server_default="web"),
    )
    op.add_column(
        "attendance_records",
        sa.Column("check_out_source", sa.String(length=20), nullable=True),
    )
    op.add_column(
        "attendance_records",
        sa.Column("total_work_minutes", sa.Integer(), nullable=True),
    )
    op.add_column(
        "attendance_records",
        sa.Column("late_minutes", sa.Integer(), nullable=True),
    )
    op.add_column(
        "attendance_records",
        sa.Column("early_leave_minutes", sa.Integer(), nullable=True),
    )
    op.add_column(
        "attendance_records",
        sa.Column("created_at", sa.DateTime(), nullable=True),
    )
    op.add_column(
        "attendance_records",
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )
    op.create_unique_constraint(
        "uq_attendance_records_employee_id_attendance_date",
        "attendance_records",
        ["employee_id", "attendance_date"],
    )
    op.create_index(
        op.f("ix_attendance_records_attendance_date"),
        "attendance_records",
        ["attendance_date"],
        unique=False,
    )
    op.create_index(
        op.f("ix_attendance_records_employee_id_attendance_date"),
        "attendance_records",
        ["employee_id", "attendance_date"],
        unique=False,
    )

    bind = op.get_bind()
    if bind.dialect.name == "mssql":
        op.execute(
            """
            DECLARE @ConstraintName nvarchar(200)
            SELECT @ConstraintName = d.name
            FROM sys.default_constraints d
            INNER JOIN sys.columns c ON d.parent_column_id = c.column_id AND d.parent_object_id = c.object_id
            WHERE d.parent_object_id = OBJECT_ID('shifts')
            AND c.name = 'half_day_hours'
            IF @ConstraintName IS NOT NULL
                EXEC('ALTER TABLE shifts DROP CONSTRAINT ' + @ConstraintName)
            """
        )
        op.execute(
            """
            DECLARE @ConstraintName nvarchar(200)
            SELECT @ConstraintName = d.name
            FROM sys.default_constraints d
            INNER JOIN sys.columns c ON d.parent_column_id = c.column_id AND d.parent_object_id = c.object_id
            WHERE d.parent_object_id = OBJECT_ID('shifts')
            AND c.name = 'short_leave_hours'
            IF @ConstraintName IS NOT NULL
                EXEC('ALTER TABLE shifts DROP CONSTRAINT ' + @ConstraintName)
            """
        )

    op.alter_column(
        "shifts",
        "half_day_hours",
        existing_type=sa.Integer(),
        type_=sa.Float(),
        existing_nullable=False,
    )
    op.alter_column(
        "shifts",
        "short_leave_hours",
        existing_type=sa.Integer(),
        type_=sa.Float(),
        existing_nullable=False,
    )

    if bind.dialect.name == "mssql":
        op.execute("ALTER TABLE shifts ADD CONSTRAINT DF_shifts_half_day_hours DEFAULT 4.5 FOR half_day_hours")
        op.execute("ALTER TABLE shifts ADD CONSTRAINT DF_shifts_short_leave_hours DEFAULT 2.0 FOR short_leave_hours")



    op.create_table(
        "attendance_regularizations",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("employee_id", sa.Integer(), nullable=False),
        sa.Column("attendance_record_id", sa.Integer(), nullable=True),
        sa.Column("attendance_date", sa.Date(), nullable=False),
        sa.Column("requested_check_in_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("requested_check_out_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("reason", sa.String(length=500), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("reviewed_by", sa.Integer(), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("review_comment", sa.String(length=500), nullable=True),
        sa.Column("cancellation_reason", sa.String(length=500), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["attendance_record_id"], ["attendance_records.id"]),
        sa.ForeignKeyConstraint(["employee_id"], ["employees.id"]),
        sa.ForeignKeyConstraint(["reviewed_by"], ["employees.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_attendance_regularizations_employee_id"),
        "attendance_regularizations",
        ["employee_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_attendance_regularizations_attendance_record_id"),
        "attendance_regularizations",
        ["attendance_record_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_attendance_regularizations_attendance_date"),
        "attendance_regularizations",
        ["attendance_date"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        op.f("ix_attendance_regularizations_attendance_date"),
        table_name="attendance_regularizations",
    )
    op.drop_index(
        op.f("ix_attendance_regularizations_attendance_record_id"),
        table_name="attendance_regularizations",
    )
    op.drop_index(
        op.f("ix_attendance_regularizations_employee_id"),
        table_name="attendance_regularizations",
    )
    op.drop_table("attendance_regularizations")

    bind = op.get_bind()
    if bind.dialect.name == "mssql":
        op.execute(
            """
            DECLARE @ConstraintName nvarchar(200)
            SELECT @ConstraintName = d.name
            FROM sys.default_constraints d
            INNER JOIN sys.columns c ON d.parent_column_id = c.column_id AND d.parent_object_id = c.object_id
            WHERE d.parent_object_id = OBJECT_ID('shifts')
            AND c.name = 'half_day_hours'
            IF @ConstraintName IS NOT NULL
                EXEC('ALTER TABLE shifts DROP CONSTRAINT ' + @ConstraintName)
            """
        )
        op.execute(
            """
            DECLARE @ConstraintName nvarchar(200)
            SELECT @ConstraintName = d.name
            FROM sys.default_constraints d
            INNER JOIN sys.columns c ON d.parent_column_id = c.column_id AND d.parent_object_id = c.object_id
            WHERE d.parent_object_id = OBJECT_ID('shifts')
            AND c.name = 'short_leave_hours'
            IF @ConstraintName IS NOT NULL
                EXEC('ALTER TABLE shifts DROP CONSTRAINT ' + @ConstraintName)
            """
        )

    op.alter_column(
        "shifts",
        "short_leave_hours",
        existing_type=sa.Float(),
        type_=sa.Integer(),
        existing_nullable=False,
    )
    op.alter_column(
        "shifts",
        "half_day_hours",
        existing_type=sa.Float(),
        type_=sa.Integer(),
        existing_nullable=False,
    )

    if bind.dialect.name == "mssql":
        op.execute("ALTER TABLE shifts ADD CONSTRAINT DF_shifts_half_day_hours DEFAULT 4 FOR half_day_hours")
        op.execute("ALTER TABLE shifts ADD CONSTRAINT DF_shifts_short_leave_hours DEFAULT 2 FOR short_leave_hours")



    op.drop_index(op.f("ix_attendance_records_employee_id_attendance_date"), table_name="attendance_records")
    op.drop_index(op.f("ix_attendance_records_attendance_date"), table_name="attendance_records")
    op.drop_constraint(
        "uq_attendance_records_employee_id_attendance_date",
        "attendance_records",
        type_="unique",
    )
    op.drop_column("attendance_records", "updated_at")
    op.drop_column("attendance_records", "created_at")
    op.drop_column("attendance_records", "early_leave_minutes")
    op.drop_column("attendance_records", "late_minutes")
    op.drop_column("attendance_records", "total_work_minutes")
    op.drop_column("attendance_records", "check_out_source")
    op.drop_column("attendance_records", "check_in_source")
    op.drop_column("attendance_records", "work_mode")
    op.drop_column("attendance_records", "attendance_date")

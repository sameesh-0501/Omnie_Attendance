"""add shifts and holidays tables

Revision ID: 55a31cad9063
Revises: 2d7c1e1d8b9f
Create Date: 2026-06-05 20:15:35.654443

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '55a31cad9063'
down_revision: Union[str, Sequence[str], None] = '2d7c1e1d8b9f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Create holidays table
    op.create_table(
        'holidays',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=150), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('type', sa.String(length=20), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('created_by', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.Date(), nullable=False),
        sa.ForeignKeyConstraint(['created_by'], ['employees.id'], ),
        sa.PrimaryKeyConstraint('id'),
    )

    # Create week_offs table (must exist before employee_shifts references shifts)
    op.create_table(
        'week_offs',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('shift_id', sa.Integer(), nullable=False),
        sa.Column('day_of_week', sa.Integer(), nullable=False),
        sa.Column('week_type', sa.String(length=20), nullable=False),
        sa.ForeignKeyConstraint(['shift_id'], ['shifts.id'], ),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_week_offs_shift_id'), 'week_offs', ['shift_id'], unique=False)

    # Create employee_shifts table
    op.create_table(
        'employee_shifts',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('employee_id', sa.Integer(), nullable=False),
        sa.Column('shift_id', sa.Integer(), nullable=False),
        sa.Column('effective_from', sa.Date(), nullable=False),
        sa.Column('effective_to', sa.Date(), nullable=True),
        sa.Column('assigned_by', sa.Integer(), nullable=False),
        sa.Column('reason', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.Date(), nullable=False),
        sa.ForeignKeyConstraint(['assigned_by'], ['employees.id'], ),
        sa.ForeignKeyConstraint(['employee_id'], ['employees.id'], ),
        sa.ForeignKeyConstraint(['shift_id'], ['shifts.id'], ),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_employee_shifts_assigned_by'), 'employee_shifts', ['assigned_by'], unique=False)
    op.create_index(op.f('ix_employee_shifts_employee_id'), 'employee_shifts', ['employee_id'], unique=False)
    op.create_index(op.f('ix_employee_shifts_shift_id'), 'employee_shifts', ['shift_id'], unique=False)

    # Create holiday_employee_exceptions table
    op.create_table(
        'holiday_employee_exceptions',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('holiday_id', sa.Integer(), nullable=False),
        sa.Column('employee_id', sa.Integer(), nullable=False),
        sa.Column('reason', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.Date(), nullable=False),
        sa.ForeignKeyConstraint(['employee_id'], ['employees.id'], ),
        sa.ForeignKeyConstraint(['holiday_id'], ['holidays.id'], ),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_holiday_employee_exceptions_employee_id'), 'holiday_employee_exceptions', ['employee_id'], unique=False)
    op.create_index(op.f('ix_holiday_employee_exceptions_holiday_id'), 'holiday_employee_exceptions', ['holiday_id'], unique=False)

    # Add new columns to existing shifts table
    op.add_column('shifts', sa.Column('is_night_shift', sa.Boolean(), nullable=False, server_default='0'))
    op.add_column('shifts', sa.Column('grace_minutes', sa.Integer(), nullable=False, server_default='0'))
    op.add_column('shifts', sa.Column('half_day_hours', sa.Integer(), nullable=False, server_default='0'))
    op.add_column('shifts', sa.Column('short_leave_hours', sa.Integer(), nullable=False, server_default='0'))
    op.add_column('shifts', sa.Column('is_active', sa.Boolean(), nullable=False, server_default='1'))
    op.add_column('shifts', sa.Column('created_by', sa.Integer(), nullable=True))
    op.add_column('shifts', sa.Column('created_at', sa.Date(), nullable=True))
    op.create_index(op.f('ix_shifts_created_by'), 'shifts', ['created_by'], unique=False)
    op.create_foreign_key('fk_shifts_created_by', 'shifts', 'employees', ['created_by'], ['id'])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint('fk_shifts_created_by', 'shifts', type_='foreignkey')
    op.drop_index(op.f('ix_shifts_created_by'), table_name='shifts')
    op.drop_column('shifts', 'created_at')
    op.drop_column('shifts', 'created_by')
    op.drop_column('shifts', 'is_active')
    op.drop_column('shifts', 'short_leave_hours')
    op.drop_column('shifts', 'half_day_hours')
    op.drop_column('shifts', 'grace_minutes')
    op.drop_column('shifts', 'is_night_shift')
    op.drop_index(op.f('ix_holiday_employee_exceptions_holiday_id'), table_name='holiday_employee_exceptions')
    op.drop_index(op.f('ix_holiday_employee_exceptions_employee_id'), table_name='holiday_employee_exceptions')
    op.drop_table('holiday_employee_exceptions')
    op.drop_index(op.f('ix_employee_shifts_shift_id'), table_name='employee_shifts')
    op.drop_index(op.f('ix_employee_shifts_employee_id'), table_name='employee_shifts')
    op.drop_index(op.f('ix_employee_shifts_assigned_by'), table_name='employee_shifts')
    op.drop_table('employee_shifts')
    op.drop_index(op.f('ix_week_offs_shift_id'), table_name='week_offs')
    op.drop_table('week_offs')
    op.drop_table('holidays')

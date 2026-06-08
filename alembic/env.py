from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

import os
import sys

sys.path.insert(
    0,
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "apps", "api", "src")
    ),
)

from db.base import Base
from core.config import config as app_config
from domain.department import model as department_model  # noqa: F401
from domain.attendance.models import AttendanceRecord  # noqa: F401
from domain.attendance_regularizations.models import AttendanceRegularization  # noqa: F401
from domain.shifts.models import Shift, WeekOff, EmployeeShift  # noqa: F401
from domain.holidays.models import Holiday, HolidayEmployeeException  # noqa: F401
from domain.designation import model as designation_model  # noqa: F401
from domain.employee import model as employee_model  # noqa: F401
from domain.employee_manager_mapping import model as employee_manager_mapping_model  # noqa: F401,E501
from domain.permissions import model as permissions_model  # noqa: F401
from domain.role_permissions import model as role_permissions_model  # noqa: F401
from domain.roles import model as roles_model  # noqa: F401
from domain.user_roles import model as user_roles_model  # noqa: F401

target_metadata = Base.metadata
settings = app_config()
config.set_main_option(
    "sqlalchemy.url",
    settings.database_url.replace("%", "%%"),
)

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = settings.database_url
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

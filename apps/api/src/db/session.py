from collections.abc import Generator
from functools import lru_cache

from sqlalchemy import event
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from core.config import config

from domain.department import model as department_model  # noqa: F401
from domain.designation import model as designation_model  # noqa: F401
from domain.employee import model as employee_model  # noqa: F401
from domain.employee_manager_mapping import model as employee_manager_mapping_model  # noqa: F401,E501
from domain.permissions import model as permissions_model  # noqa: F401
from domain.role_permissions import model as role_permissions_model  # noqa: F401
from domain.roles import model as roles_model  # noqa: F401
from domain.user_roles import model as user_roles_model  # noqa: F401
from domain.attendance.models import AttendanceRecord  # noqa: F401
from domain.attendance_regularizations.models import AttendanceRegularization  # noqa: F401
from domain.shifts.models import Shift, WeekOff, EmployeeShift  # noqa: F401
from domain.holidays.models import Holiday, HolidayEmployeeException  # noqa: F401


@lru_cache
def get_engine() -> Engine:
    settings = config()
    engine = create_engine(
        settings.database_url,
        pool_pre_ping=True,
        future=True,
    )

    with engine.connect():
        pass

    @event.listens_for(engine, "connect")
    def set_request_timeout(dbapi_connection, _connection_record) -> None:
        if hasattr(dbapi_connection, "timeout"):
            dbapi_connection.timeout = settings.database_request_timeout_seconds

    return engine


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=get_engine(), future=True)


def get_session() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

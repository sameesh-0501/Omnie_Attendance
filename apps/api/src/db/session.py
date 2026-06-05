from collections.abc import Generator

from sqlalchemy import event
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from core.config import config


def get_engine() -> Engine:
    settings = config()
    engine = create_engine(
        settings.database_url,
        pool_pre_ping=True,
        future=True,
    )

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


from datetime import date

from sqlalchemy.orm import Session

from domain.holidays.models import Holiday, HolidayEmployeeException


# Repository helpers only — business rules belong in services layer


def create_holiday(db: Session, holiday_data: dict) -> Holiday:
    holiday = Holiday(**holiday_data)
    db.add(holiday)
    db.commit()
    db.refresh(holiday)
    return holiday


def list_holidays(db: Session, year: int | None = None, type: str | None = None) -> list[Holiday]:
    query = db.query(Holiday).filter(Holiday.is_active == True)
    if year:
        from sqlalchemy import extract
        query = query.filter(extract("year", Holiday.date) == year)
    if type:
        query = query.filter(Holiday.type == type)
    return query.order_by(Holiday.date.asc()).all()


def get_holiday(db: Session, holiday_id: int) -> Holiday | None:
    return db.query(Holiday).filter(Holiday.id == holiday_id).first()


def update_holiday(db: Session, holiday_id: int, update_data: dict) -> Holiday | None:
    holiday = get_holiday(db, holiday_id)
    if not holiday:
        return None
    for key, value in update_data.items():
        setattr(holiday, key, value)
    db.commit()
    db.refresh(holiday)
    return holiday


def set_holiday_active(db: Session, holiday_id: int, active: bool) -> Holiday | None:
    holiday = get_holiday(db, holiday_id)
    if not holiday:
        return None
    holiday.is_active = active
    db.commit()
    db.refresh(holiday)
    return holiday


def list_holiday_exceptions_for_employee(db: Session, employee_id: int):
    return db.query(HolidayEmployeeException).filter(HolidayEmployeeException.employee_id == employee_id).all()


def is_holiday(db: Session, holiday_date: date, employee_id: int) -> bool:
    holiday = db.query(Holiday).filter(
        Holiday.date == holiday_date,
        Holiday.is_active == True
    ).first()
    if not holiday:
        return False

    exception = db.query(HolidayEmployeeException).filter(
        HolidayEmployeeException.holiday_id == holiday.id,
        HolidayEmployeeException.employee_id == employee_id
    ).first()
    return exception is None




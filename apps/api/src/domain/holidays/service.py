from datetime import date

from sqlalchemy.orm import Session

from domain.holidays.models import Holiday, HolidayEmployeeException
from domain.holidays.schema import HolidayCreate, HolidayUpdate


# ─── Holiday Services ─────────────────────────────────────


def create_holiday(db: Session, data: HolidayCreate, created_by: int) -> Holiday:
    # check duplicate date + type
    existing = db.query(Holiday).filter(
        Holiday.date == data.date,
        Holiday.type == data.type,
        Holiday.is_active == True
    ).first()
    if existing:
        raise ValueError(f"A {data.type} holiday already exists on {data.date}")

    holiday = Holiday(
        name=data.name,
        date=data.date,
        type=data.type,
        is_active=True,
        created_by=created_by,
        created_at=date.today(),
    )
    db.add(holiday)
    db.commit()
    db.refresh(holiday)
    return holiday


def get_all_holidays(db: Session, year: int | None = None, type: str | None = None) -> list[Holiday]:
    query = db.query(Holiday).filter(Holiday.is_active == True)

    if year:
        from sqlalchemy import extract
        query = query.filter(extract("year", Holiday.date) == year)
    if type:
        query = query.filter(Holiday.type == type)

    return query.order_by(Holiday.date.asc()).all()


def get_holiday(db: Session, holiday_id: int) -> Holiday | None:
    return db.query(Holiday).filter(
        Holiday.id == holiday_id,
        Holiday.is_active == True
    ).first()


def update_holiday(db: Session, holiday_id: int, data: HolidayUpdate) -> Holiday | None:
    holiday = get_holiday(db, holiday_id)
    if not holiday:
        return None

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(holiday, field, value)

    db.commit()
    db.refresh(holiday)
    return holiday


def deactivate_holiday(db: Session, holiday_id: int) -> Holiday | None:
    holiday = get_holiday(db, holiday_id)
    if not holiday:
        return None

    holiday.is_active = False
    db.commit()
    db.refresh(holiday)
    return holiday


def get_employee_holidays(db: Session, employee_id: int, year: int | None = None) -> list[Holiday]:
    # get all active holidays
    query = db.query(Holiday).filter(Holiday.is_active == True)

    if year:
        from sqlalchemy import extract
        query = query.filter(extract("year", Holiday.date) == year)

    all_holidays = query.all()

    # get holidays this employee is exempted from
    exceptions = db.query(HolidayEmployeeException).filter(
        HolidayEmployeeException.employee_id == employee_id
    ).all()
    exempted_ids = {e.holiday_id for e in exceptions}

    # return holidays excluding exempted ones
    return [h for h in all_holidays if h.id not in exempted_ids]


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




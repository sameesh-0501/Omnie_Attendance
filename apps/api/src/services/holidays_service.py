from datetime import date

from sqlalchemy.orm import Session

from domain import holidays as domain_holidays
from domain import employee as domain_employee


def create_holiday(db: Session, name: str, date_: date, type_: str, created_by: int, department_id: int | None = None):
    # prevent duplicates for same date+type+department
    query = db.query(domain_holidays.models.Holiday).filter(
        domain_holidays.models.Holiday.date == date_,
        domain_holidays.models.Holiday.type == type_,
        domain_holidays.models.Holiday.is_active == True,
    )
    if department_id:
        query = query.filter(domain_holidays.models.Holiday.department_id == department_id)
    else:
        query = query.filter(domain_holidays.models.Holiday.department_id.is_(None))

    if query.first():
        raise ValueError(f"A {type_} holiday already exists on {date_}")

    holiday_data = {
        "name": name,
        "date": date_,
        "type": type_,
        "is_active": True,
        "created_by": created_by,
        "created_at": date.today(),
        "department_id": department_id,
    }
    return domain_holidays.service.create_holiday(db, holiday_data)


def get_all_holidays(db: Session, year: int | None = None, type_: str | None = None, department_id: int | None = None):
    # delegate to domain helper then filter by department if provided
    holidays = domain_holidays.service.list_holidays(db, year=year, type=type_)
    if department_id is None:
        return holidays
    return [h for h in holidays if (h.department_id is None or h.department_id == department_id)]


def get_employee_holidays(db: Session, employee_id: int, year: int | None = None):
    emp = domain_employee.service.get_by_id(db, employee_id)
    if not emp:
        raise ValueError(f"Employee {employee_id} not found")

    # all active holidays for year
    all_holidays = domain_holidays.service.list_holidays(db, year=year)

    # employee exceptions
    exceptions = domain_holidays.service.list_holiday_exceptions_for_employee(db, employee_id)
    exempted_ids = {e.holiday_id for e in exceptions}

    # include holidays that are global (department_id None) or matching employee's department
    dept_id = getattr(emp, "department_id", None)
    result = []
    for h in all_holidays:
        if h.id in exempted_ids:
            continue
        if h.department_id is None or (dept_id is not None and h.department_id == dept_id):
            result.append(h)

    return result

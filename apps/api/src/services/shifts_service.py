from datetime import timedelta, date

from sqlalchemy.orm import Session

from domain import shifts as domain_shifts
from domain import employee as domain_employee
from domain import department as domain_department


def assign_shift_to_employee(db: Session, employee_id: int, shift_id: int, effective_from: date, assigned_by: int, reason: str | None = None):
    # check employee exists
    emp = domain_employee.service.get_by_id(db, employee_id)
    if not emp:
        raise ValueError(f"Employee {employee_id} not found")

    # check shift exists and active
    shift = domain_shifts.service.get_shift(db, shift_id)
    if not shift or not shift.is_active:
        raise ValueError(f"Shift {shift_id} not found or inactive")

    # close existing active shift if any
    existing = domain_shifts.service.get_active_employee_shift(db, employee_id)
    if existing:
        if existing.shift_id == shift_id:
            raise ValueError("Employee is already on this shift")
        existing.effective_to = effective_from - timedelta(days=1)
        db.commit()

    # create new assignment
    dept_id = getattr(emp, "department_id", None)
    return domain_shifts.service.create_employee_shift_record(
        db,
        employee_id=employee_id,
        shift_id=shift_id,
        effective_from=effective_from,
        effective_to=None,
        assigned_by=assigned_by,
        reason=reason,
        department_id=dept_id,
    )


def assign_shift_to_department(db: Session, department_id: int, shift_id: int, effective_from: date, assigned_by: int, reason: str | None = None):
    # verify department
    dept = domain_department.service.get_by_id(db, department_id)
    if not dept:
        raise ValueError(f"Department {department_id} not found")

    # verify shift
    shift = domain_shifts.service.get_shift(db, shift_id)
    if not shift or not shift.is_active:
        raise ValueError(f"Shift {shift_id} not found or inactive")

    # get employees in department
    from domain.employee.model import Employee

    employees = db.query(Employee).filter(Employee.department_id == department_id).all()

    created = []
    for emp in employees:
        # close existing
        existing = domain_shifts.service.get_active_employee_shift(db, emp.id)
        if existing:
            if existing.shift_id == shift_id:
                # already on same shift — skip
                continue
            existing.effective_to = effective_from - timedelta(days=1)
            db.commit()

        rec = domain_shifts.service.create_employee_shift_record(
            db,
            employee_id=emp.id,
            shift_id=shift_id,
            effective_from=effective_from,
            effective_to=None,
            assigned_by=assigned_by,
            reason=reason,
            department_id=department_id,
        )
        created.append(rec)

    return created


def get_employees_by_shift(db: Session, shift_id: int):
    return domain_shifts.service.list_active_assignments_by_shift(db, shift_id)


def create_new_shift(db: Session, data, created_by: int):
    # check duplicate name
    existing = db.query(domain_shifts.models.Shift).filter(
        domain_shifts.models.Shift.name == data.name,
        domain_shifts.models.Shift.is_active == True,
    ).first()
    if existing:
        raise ValueError(f"Shift '{data.name}' already exists")

    # create shift record
    shift = domain_shifts.service.create_shift(db, {
        "name": data.name,
        "start_time": data.start_time,
        "end_time": data.end_time,
        "is_night_shift": data.is_night_shift,
        "grace_minutes": data.grace_minutes,
        "half_day_hours": data.half_day_hours,
        "short_leave_hours": data.short_leave_hours,
        "created_by": created_by,
        "created_at": date.today(),
    })

    # create week offs
    for wo in getattr(data, "week_offs", []):
        w = domain_shifts.models.WeekOff(
            shift_id=shift.id, day_of_week=wo.day_of_week, week_type=wo.week_type
        )
        db.add(w)

    db.commit()
    db.refresh(shift)
    return shift


def deactivate_shift(db: Session, shift_id: int):
    # ensure no active assignments
    active_assignments = domain_shifts.service.list_active_assignments_by_shift(db, shift_id)
    if active_assignments:
        raise ValueError(f"Cannot deactivate — {len(active_assignments)} employees are currently on this shift")
    return domain_shifts.service.set_shift_active(db, shift_id, False)


def get_all_shifts(db: Session):
    return domain_shifts.service.list_shifts(db)


def get_shift(db: Session, shift_id: int):
    return domain_shifts.service.get_shift(db, shift_id)


def update_shift(db: Session, shift_id: int, data):
    # convert pydantic to dict if needed
    upd = data.model_dump(exclude_unset=True) if hasattr(data, "model_dump") else data
    return domain_shifts.service.update_shift(db, shift_id, upd)


def get_current_employee_shift(db: Session, employee_id: int):
    return domain_shifts.service.get_active_employee_shift(db, employee_id)


def get_employee_shift_history(db: Session, employee_id: int):
    return domain_shifts.service.list_employee_shift_history(db, employee_id)

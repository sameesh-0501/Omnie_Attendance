from datetime import date, datetime

from sqlalchemy.orm import Session

from domain.shifts.models import EmployeeShift, Shift, WeekOff
from domain.shifts.schema import ShiftAssignRequest, ShiftCreate, ShiftUpdate


# ─── Shift Services ─────────────────────────────────────


def create_new_shift(db: Session, data: ShiftCreate, created_by: int) -> Shift:
    # check duplicate name
    existing = db.query(Shift).filter(
        Shift.name == data.name,
        Shift.is_active == True
    ).first()
    if existing:
        raise ValueError(f"Shift '{data.name}' already exists")

    # create shift
    shift = Shift(
        name=data.name,
        start_time=data.start_time,
        end_time=data.end_time,
        is_night_shift=data.is_night_shift,
        grace_minutes=data.grace_minutes,
        half_day_hours=data.half_day_hours,
        short_leave_hours=data.short_leave_hours,
        created_by=created_by,
        created_at=date.today(),
    )
    db.add(shift)
    db.flush()  # get shift.id without committing

    # create week offs
    for wo in data.week_offs:
        week_off = WeekOff(
            shift_id=shift.id,
            day_of_week=wo.day_of_week,
            week_type=wo.week_type,
        )
        db.add(week_off)

    db.commit()
    db.refresh(shift)
    return shift


def get_all_shifts(db: Session) -> list[Shift]:
    return db.query(Shift).filter(Shift.is_active == True).all()


def get_shift(db: Session, shift_id: int) -> Shift | None:
    return db.query(Shift).filter(
        Shift.id == shift_id,
        Shift.is_active == True
    ).first()


def update_shift(db: Session, shift_id: int, data: ShiftUpdate) -> Shift | None:
    shift = get_shift(db, shift_id)
    if not shift:
        return None

    # only update fields that were sent
    # model_dump converts a pydantic object into a dictionary
    # exclude_unset = True means only include fields that were actually sent in the request (not the ones that are None because they were optional)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(shift, field, value)
    
    # So .items() converts a dictionary into key-value pairs
    # setattr(obj, field, value) → Same as writing obj.field = value, but the field name comes from a variable.
    db.commit()
    db.refresh(shift)
    return shift


def deactivate_shift(db: Session, shift_id: int) -> Shift | None:
    shift = get_shift(db, shift_id)
    if not shift:
        return None

    # check if any employee is currently on this shift
    active_assignments = db.query(EmployeeShift).filter(
        EmployeeShift.shift_id == shift_id,
        EmployeeShift.effective_to == None
    ).count()

    if active_assignments > 0:
        raise ValueError(
            f"Cannot deactivate — {active_assignments} employees are currently on this shift"
        )

    shift.is_active = False
    db.commit()
    db.refresh(shift)
    return shift


def get_employees_by_shift(db: Session, shift_id: int) -> list[EmployeeShift]:
    return db.query(EmployeeShift).filter(
        EmployeeShift.shift_id == shift_id,
        EmployeeShift.effective_to == None  # only currently active
    ).all()


# ─── Employee Shift Services ─────────────────────────────


def assign_shift(db: Session, data: ShiftAssignRequest, assigned_by: int) -> EmployeeShift:
    # check employee exists
    from domain.employee.model import Employee
    employee = db.query(Employee).filter(Employee.id == data.employee_id).first()
    if not employee:
        raise ValueError(f"Employee {data.employee_id} not found")

    # check shift exists and is active
    shift = get_shift(db, data.shift_id)
    if not shift:
        raise ValueError(f"Shift {data.shift_id} not found or inactive")

    # close existing active shift if any
    existing = db.query(EmployeeShift).filter(
        EmployeeShift.employee_id == data.employee_id,
        EmployeeShift.effective_to == None
    ).first()

    if existing:
        if existing.shift_id == data.shift_id:
            raise ValueError("Employee is already on this shift")
        # close old shift — one day before new one starts
        from datetime import timedelta
        existing.effective_to = data.effective_from - timedelta(days=1)

    # create new assignment
    new_assignment = EmployeeShift(
        employee_id=data.employee_id,
        shift_id=data.shift_id,
        effective_from=data.effective_from,
        effective_to=None,
        assigned_by=assigned_by,
        reason=data.reason,
        created_at=date.today(),
    )
    db.add(new_assignment)
    db.commit()
    db.refresh(new_assignment)
    return new_assignment


def get_current_employee_shift(db: Session, employee_id: int) -> EmployeeShift | None:
    return db.query(EmployeeShift).filter(
        EmployeeShift.employee_id == employee_id,
        EmployeeShift.effective_to == None
    ).first()


def get_employee_shift_history(db: Session, employee_id: int) -> list[EmployeeShift]:
    return db.query(EmployeeShift).filter(
        EmployeeShift.employee_id == employee_id
    ).order_by(EmployeeShift.effective_from.desc()).all()






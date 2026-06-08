from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.dependencies import check_role, get_current_user, get_db
from domain.shifts.schema import (
    EmployeeShiftResponse,
    ShiftAssignRequest,
    DepartmentShiftAssignRequest,
    ShiftCreate,
    ShiftResponse,
    ShiftUpdate,
)
from services.shifts_service import (
    assign_shift_to_employee,
    assign_shift_to_department,
    create_new_shift,
    deactivate_shift,
    get_all_shifts,
    get_current_employee_shift,
    get_employee_shift_history,
    get_employees_by_shift,
    get_shift,
    update_shift,
)

router = APIRouter( tags=["Shifts"])


# ─── Shift Endpoints ─────────────────────────────────────


@router.post("/", response_model=ShiftResponse)
def create_shift_endpoint(
    shift_data: ShiftCreate,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    try:
        return create_new_shift(db, shift_data, created_by=int(current_user.id))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=list[ShiftResponse])
def list_shifts_endpoint(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return get_all_shifts(db)


@router.get("/{shift_id}", response_model=ShiftResponse)
def get_shift_endpoint(
    shift_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    shift = get_shift(db, shift_id)
    if not shift:
        raise HTTPException(status_code=404, detail="Shift not found")
    return shift


@router.put("/{shift_id}", response_model=ShiftResponse)
def update_shift_endpoint(
    shift_id: int,
    shift_data: ShiftUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    try:
        shift = update_shift(db, shift_id, shift_data)
        if not shift:
            raise HTTPException(status_code=404, detail="Shift not found")
        return shift
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.patch("/{shift_id}/deactivate", response_model=ShiftResponse)
def deactivate_shift_endpoint(
    shift_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    try:
        shift = deactivate_shift(db, shift_id)
        if not shift:
            raise HTTPException(status_code=404, detail="Shift not found")
        return shift
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{shift_id}/employees", response_model=list[EmployeeShiftResponse])
def get_shift_employees_endpoint(
    shift_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True, manager=True)),
):
    employees = get_employees_by_shift(db, shift_id)
    if not employees:
        raise HTTPException(status_code=404, detail="No employees found for this shift")
    return employees


# ─── Employee Shift Endpoints ────────────────────────────


@router.post("/assign", response_model=EmployeeShiftResponse)
def assign_shift_endpoint(
    assign_data: ShiftAssignRequest,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True, manager=True)),
):
    try:
        return assign_shift_to_employee(
            db,
            employee_id=assign_data.employee_id,
            shift_id=assign_data.shift_id,
            effective_from=assign_data.effective_from,
            assigned_by=int(current_user.id),
            reason=assign_data.reason,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/assign/department", response_model=list[EmployeeShiftResponse])
def assign_shift_department_endpoint(
    assign_data: DepartmentShiftAssignRequest,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    try:
        return assign_shift_to_department(
            db,
            department_id=assign_data.department_id,
            shift_id=assign_data.shift_id,
            effective_from=assign_data.effective_from,
            assigned_by=int(current_user.id),
            reason=assign_data.reason,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# /current must be before /{employee_id} — else FastAPI reads "current" as an int
@router.get("/employee/{employee_id}/current", response_model=EmployeeShiftResponse)
def get_current_shift_endpoint(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    shift = get_current_employee_shift(db, employee_id)
    if not shift:
        raise HTTPException(status_code=404, detail="No active shift found for this employee")
    return shift


@router.get("/employee/{employee_id}/history", response_model=list[EmployeeShiftResponse])
def get_employee_shift_history_endpoint(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True, manager=True)),
):
    history = get_employee_shift_history(db, employee_id)
    if not history:
        raise HTTPException(status_code=404, detail="No shift history found for this employee")
    return history





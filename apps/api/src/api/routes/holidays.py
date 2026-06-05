from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.dependencies import check_role, get_current_user, get_db
from domain.holidays.schema import (
    HolidayCreate,
    
    
    HolidayResponse,
    HolidayUpdate,
)
from domain.holidays.service import (
    
    create_holiday,
    deactivate_holiday,
    
    get_all_holidays,
    get_employee_holidays,
    get_holiday,
    
    update_holiday,
)

router = APIRouter(tags=["Holidays"])


# ─── Holiday Endpoints ────────────────────────────────────


@router.post("/", response_model=HolidayResponse)
def create_holiday_endpoint(
    data: HolidayCreate,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    try:
        return create_holiday(db, data, created_by=int(current_user.id))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=list[HolidayResponse])
def list_holidays_endpoint(
    year: int | None = None,
    type: str | None = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return get_all_holidays(db, year=year, type=type)


# /employee must be before /{holiday_id} — else FastAPI reads "employee" as int
@router.get("/employee/{employee_id}", response_model=list[HolidayResponse])
def get_employee_holidays_endpoint(
    employee_id: int,
    year: int | None = None,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True, manager=True)),
):
    return get_employee_holidays(db, employee_id, year=year)


@router.get("/{holiday_id}", response_model=HolidayResponse)
def get_holiday_endpoint(
    holiday_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    holiday = get_holiday(db, holiday_id)
    if not holiday:
        raise HTTPException(status_code=404, detail="Holiday not found")
    return holiday


@router.patch("/{holiday_id}", response_model=HolidayResponse)
def update_holiday_endpoint(
    holiday_id: int,
    data: HolidayUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    try:
        holiday = update_holiday(db, holiday_id, data)
        if not holiday:
            raise HTTPException(status_code=404, detail="Holiday not found")
        return holiday
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.patch("/{holiday_id}/deactivate", response_model=HolidayResponse)
def deactivate_holiday_endpoint(
    holiday_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    holiday = deactivate_holiday(db, holiday_id)
    if not holiday:
        raise HTTPException(status_code=404, detail="Holiday not found")
    return holiday



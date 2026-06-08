from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.dependencies import check_role, get_current_user, get_db
from domain.holidays.schema import (
    HolidayCreate,
    
    
    HolidayResponse,
    HolidayUpdate,
)
from services.holidays_service import (
    create_holiday,
    get_all_holidays,
    get_employee_holidays,
)
from domain.holidays import service as domain_holiday_service
from domain.holidays.service import get_holiday, update_holiday

router = APIRouter(tags=["Holidays"])


# ─── Holiday Endpoints ────────────────────────────────────


@router.post("/", response_model=HolidayResponse)
def create_holiday_endpoint(
    data: HolidayCreate,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    try:
        return create_holiday(db, name=data.name, date_=data.date, type_=data.type, created_by=int(current_user.id), department_id=getattr(data, "department_id", None))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=list[HolidayResponse])
def list_holidays_endpoint(
    year: int | None = None,
    type: str | None = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return get_all_holidays(db, year=year, type_=type)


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
        upd = data.model_dump(exclude_unset=True) if hasattr(data, "model_dump") else data
        holiday = update_holiday(db, holiday_id, upd)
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
    holiday = domain_holiday_service.set_holiday_active(db, holiday_id, False)
    if not holiday:
        raise HTTPException(status_code=404, detail="Holiday not found")
    return holiday



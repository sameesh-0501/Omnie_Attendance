"""Attendance API routes."""

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from core.dependencies import get_db, get_request_user
from domain.attendance.schemas import (
    AttendanceCalendarDayRead,
    AttendanceCheckInRequest,
    AttendanceCheckOutRequest,
    AttendanceRecordPage,
    AttendanceRecordRead,
    AttendanceStatusRead,
    AttendanceSummary,
    AttendanceTodayRead,
)
from domain.auth import CurrentUser
from services.attendance_service import AttendanceServiceError, make_attendance_service
from services.dashboard import DashboardService

router = APIRouter()


def _attendance_service(db: Session, current_user: CurrentUser):
    return make_attendance_service(db, current_user)


def _raise_service_error(error: AttendanceServiceError) -> None:
    raise HTTPException(status_code=error.status_code, detail={"error_code": error.error_code, "message": error.message})


@router.get("/records", response_model=AttendanceRecordPage)
def get_records(
    employee_id: int | None = None,
    department_id: int | None = None,
    status: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    page: int | None = Query(default=None, ge=1),
    page_size: int | None = Query(default=None, ge=1),
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_request_user()),
):
    try:
        service = _attendance_service(db, current_user)
        items, total = service.list_records(
            employee_id=employee_id,
            department_id=department_id,
            status=status,
            date_from=date_from,
            date_to=date_to,
            page=page,
            page_size=page_size,
        )
        normalized_page, normalized_page_size = service._normalize_page(page, page_size)
        return {
            "items": items,
            "total": total,
            "page": normalized_page,
            "page_size": normalized_page_size,
        }
    except AttendanceServiceError as error:
        _raise_service_error(error)


@router.get("/summary", response_model=AttendanceSummary)
def get_summary(
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_request_user()),
):
    return DashboardService().get_summary(db, current_user)


@router.get("/today", response_model=AttendanceTodayRead)
def get_today(
    employee_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_request_user()),
):
    try:
        return _attendance_service(db, current_user).get_today(employee_id=employee_id)
    except AttendanceServiceError as error:
        _raise_service_error(error)


@router.get("/status", response_model=AttendanceStatusRead)
def get_status(
    employee_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_request_user()),
):
    try:
        return _attendance_service(db, current_user).get_status(employee_id=employee_id)
    except AttendanceServiceError as error:
        _raise_service_error(error)


@router.get("/calendar", response_model=list[AttendanceCalendarDayRead])
def get_calendar(
    year: int | None = None,
    month: int | None = None,
    employee_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_request_user()),
):
    try:
        return _attendance_service(db, current_user).get_calendar(
            employee_id=employee_id,
            year=year,
            month=month,
        )
    except AttendanceServiceError as error:
        _raise_service_error(error)


@router.post("/check-in", response_model=AttendanceRecordRead)
def check_in(
    payload: AttendanceCheckInRequest,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_request_user()),
):
    try:
        return _attendance_service(db, current_user).check_in(payload)
    except AttendanceServiceError as error:
        _raise_service_error(error)


@router.post("/check-out", response_model=AttendanceRecordRead)
def check_out(
    payload: AttendanceCheckOutRequest,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_request_user()),
):
    try:
        return _attendance_service(db, current_user).check_out(payload)
    except AttendanceServiceError as error:
        _raise_service_error(error)

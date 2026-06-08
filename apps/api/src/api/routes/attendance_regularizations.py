"""Attendance regularization API routes."""

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from core.dependencies import get_db, get_request_user
from domain.attendance_regularizations.schemas import (
    AttendanceRegularizationCancel,
    AttendanceRegularizationCreate,
    AttendanceRegularizationPage,
    AttendanceRegularizationRead,
    AttendanceRegularizationReview,
)
from domain.auth import CurrentUser
from services.attendance_regularization_service import make_regularization_service
from services.attendance_service import AttendanceServiceError

router = APIRouter()


def _service(db: Session, current_user: CurrentUser):
    return make_regularization_service(db, current_user)


def _raise(error: AttendanceServiceError) -> None:
    raise HTTPException(
        status_code=error.status_code,
        detail={"error_code": error.error_code, "message": error.message},
    )


@router.post("", response_model=AttendanceRegularizationRead)
def create_regularization(
    payload: AttendanceRegularizationCreate,
    employee_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_request_user()),
):
    try:
        return _service(db, current_user).create_regularization(payload, employee_id=employee_id)
    except AttendanceServiceError as error:
        _raise(error)


@router.get("", response_model=AttendanceRegularizationPage)
def list_regularizations(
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
        service = _service(db, current_user)
        items, total = service.list_regularizations(
            employee_id=employee_id,
            department_id=department_id,
            status=status,
            date_from=date_from,
            date_to=date_to,
            page=page,
            page_size=page_size,
        )
        normalized_page, normalized_page_size = service.attendance_service._normalize_page(page, page_size)
        return {
            "items": items,
            "total": total,
            "page": normalized_page,
            "page_size": normalized_page_size,
        }
    except AttendanceServiceError as error:
        _raise(error)


@router.get("/{regularization_id}", response_model=AttendanceRegularizationRead)
def get_regularization(
    regularization_id: int,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_request_user()),
):
    try:
        return _service(db, current_user).get_regularization(regularization_id)
    except AttendanceServiceError as error:
        _raise(error)


@router.patch("/{regularization_id}/review", response_model=AttendanceRegularizationRead)
def review_regularization(
    regularization_id: int,
    payload: AttendanceRegularizationReview,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_request_user()),
):
    try:
        return _service(db, current_user).review_regularization(regularization_id, payload)
    except AttendanceServiceError as error:
        _raise(error)


@router.patch("/{regularization_id}/cancel", response_model=AttendanceRegularizationRead)
def cancel_regularization(
    regularization_id: int,
    payload: AttendanceRegularizationCancel,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_request_user()),
):
    try:
        return _service(db, current_user).cancel_regularization(
            regularization_id,
            payload.cancellation_reason,
        )
    except AttendanceServiceError as error:
        _raise(error)

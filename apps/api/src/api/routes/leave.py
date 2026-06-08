"""Leave API routes."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.dependencies import check_role, get_db, get_request_user
from domain.leave.schema import (
    LeaveApplyRequest,
    LeaveRejectRequest,
    LeaveResponse,
    LeaveSummaryResponse,
    LeaveTypeCreate,
    LeaveTypeResponse,
)
from services.leave_service import (
    approve_leave,
    apply_for_leave,
    cancel_leave,
    create_new_leave_type,
    get_all_leave_types,
    get_leave_summary,
    get_my_leave_requests,
    get_pending_leave_requests,
    reject_leave,
)


router = APIRouter(tags=["Leaves"])


@router.post("/types", response_model=LeaveTypeResponse)
def create_leave_type_endpoint(
    data: LeaveTypeCreate,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    try:
        return create_new_leave_type(db, data, current_user)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@router.get("/types", response_model=list[LeaveTypeResponse])
def list_leave_types_endpoint(db: Session = Depends(get_db)):
    return get_all_leave_types(db)


@router.post("/apply", response_model=LeaveResponse)
def apply_leave_endpoint(
    data: LeaveApplyRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_request_user()),
):
    try:
        return apply_for_leave(db, data, current_user)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@router.get("/my-requests", response_model=list[LeaveResponse])
def my_requests_endpoint(
    db: Session = Depends(get_db),
    current_user=Depends(get_request_user()),
):
    return get_my_leave_requests(db, current_user)


@router.get("/my-summary", response_model=LeaveSummaryResponse)
def my_leave_summary_endpoint(
    db: Session = Depends(get_db),
    current_user=Depends(get_request_user()),
):
    return get_leave_summary(db, current_user)


@router.get("/pending", response_model=list[LeaveResponse])
def pending_requests_endpoint(
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True, manager=True)),
):
    return get_pending_leave_requests(db, current_user)


@router.post("/{leave_id}/approve", response_model=LeaveResponse)
def approve_leave_endpoint(
    leave_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True, manager=True)),
):
    try:
        leave = approve_leave(db, leave_id, current_user)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")

    return leave


@router.post("/{leave_id}/reject", response_model=LeaveResponse)
def reject_leave_endpoint(
    leave_id: int,
    data: LeaveRejectRequest,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True, manager=True)),
):
    try:
        leave = reject_leave(db, leave_id, data.rejection_reason, current_user)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")

    return leave


@router.post("/{leave_id}/cancel", response_model=LeaveResponse)
def cancel_leave_endpoint(
    leave_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_request_user()),
):
    try:
        leave = cancel_leave(db, leave_id, current_user)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")

    return leave

# app/routers/designations.py
"""Designation API endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.dependencies import check_role, get_db
from domain.employee.service import get_by_email
from core.dependencies import get_request_user
from domain.designation.schema import (
    DesignationCreate,
    DesignationResponse,
    DesignationUpdate,
)

from services.designation_service import (
    create_new_designation,
    delete_existing_designation,
    get_all_designations,
    get_designation,
    get_employee_designation,
    update_existing_designation,
)

router = APIRouter(prefix="/designations", tags=["Designations"],)


@router.post("/", response_model=DesignationResponse,)
def create_designation_endpoint(
    designation: DesignationCreate,
    db: Session = Depends(get_db),
    current_user=Depends(
        check_role(admin=True, hr=True)
    ),
):
    result = create_new_designation(db, designation,)
    if not result:
        raise HTTPException(status_code=400, detail="Designation already exists",)
    return result


@router.get("/", response_model=list[DesignationResponse],)
def list_designations_endpoint(db: Session = Depends(get_db), ):
    return get_all_designations(db)


@router.get("/me", response_model=DesignationResponse,)
def get_my_designation_endpoint(
    db: Session = Depends(get_db),
    current_user=Depends(get_request_user()),
):
    if not current_user.email:
        raise HTTPException(status_code=404, detail="No employee linked to user")

    employee = get_by_email(db, current_user.email)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    designation = get_employee_designation(db, employee,)
    if not designation:
        raise HTTPException(status_code=404, detail="No designation assigned",)
    return designation


@router.get("/{designation_id}", response_model=DesignationResponse,)
def get_designation_endpoint(designation_id: int, 
    db: Session = Depends(get_db),
    current_user=Depends(
    check_role(admin=True, hr=True)
    ),
):
    designation = get_designation(db, designation_id,)
    if not designation:
        raise HTTPException(status_code=404, detail="Designation not found",)
    return designation


@router.put("/{designation_id}", response_model=DesignationResponse,)
def update_designation_endpoint(
    designation_id: int,
    update_data: DesignationUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(
        check_role(admin=True, hr=True)
    ),
):
    designation = update_existing_designation(db, designation_id, update_data,)
    if not designation:
        raise HTTPException(status_code=404, detail="Designation not found",)
    return designation


@router.delete("/{designation_id}")
def delete_designation_endpoint(
    designation_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(
        check_role(admin=True, hr=True)
    ),
):
    designation = delete_existing_designation(db, designation_id,)
    if not designation:
        raise HTTPException(status_code=404, detail="Designation not found",)
    return {
        "message": "Designation deleted successfully"
    }

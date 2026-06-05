# app/routers/employees.py
"""Employee API routes."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.dependencies import check_role, get_db
from core.dependencies import get_request_user
from domain.employee.service import get_by_email
from domain.employee.schema import EmployeeCreate, EmployeeResponse, EmployeeUpdate
from services.employee_service import (
    create_new_employee,
    delete_existing_employee,
    get_all_employees,
    get_employee,
    update_existing_employee,
)

router = APIRouter(prefix="/employees", tags=["Employees"])


@router.post("/", response_model=EmployeeResponse)
def create_employee_endpoint(
    employee: EmployeeCreate,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    try:
        result = create_new_employee(db, employee)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    if not result:
        raise HTTPException(
            status_code=400,
            detail="Employee with this email already exists",
    )

    return result


@router.get("/", response_model=list[EmployeeResponse])
def list_employees_endpoint(
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    return get_all_employees(db)


@router.get("/me", response_model=EmployeeResponse)
def get_me_endpoint(
    db: Session = Depends(get_db),
    current_user=Depends(get_request_user()),
):
    if not current_user.email:
        raise HTTPException(status_code=404, detail="Employee not linked to user")

    employee = get_by_email(db, current_user.email)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    return employee


@router.get("/{employee_code}", response_model=EmployeeResponse)
def get_employee_endpoint(
    employee_code: str,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    employee = get_employee(db, employee_code)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


@router.put("/{employee_code}", response_model=EmployeeResponse)
def update_employee_endpoint(
    employee_code: str,
    update_data: EmployeeUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    try:
        employee = update_existing_employee(db, employee_code, update_data)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    return employee


@router.delete("/{employee_code}")
def delete_employee_endpoint(
    employee_code: str,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    try:
        employee = delete_existing_employee(db, employee_code)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    return {"message": "Employee deactivated successfully"}

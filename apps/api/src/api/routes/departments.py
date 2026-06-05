# app/routers/departments.py
"""Department API routes."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.dependencies import check_role, get_db
from domain.department.schema import (
    DepartmentCreate,
    DepartmentResponse,
    DepartmentUpdate,
)
from services.department_service import (
    create_new_department,
    delete_existing_department,
    get_all_departments,
    get_department,
    update_existing_department,
)


router = APIRouter(prefix="/departments", tags=["Departments"])


@router.post("/", response_model=DepartmentResponse)
def create_department_endpoint(
    department: DepartmentCreate,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    try:
        result = create_new_department(db, department)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    if not result:
        raise HTTPException(
            status_code=400,
            detail="Department with this name already exists",
        )

    return result


@router.delete("/{department_id}")
def delete_department_endpoint(
    department_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    try:
        department = delete_existing_department(db, department_id)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    if not department:
        raise HTTPException(status_code=404, detail="Department not found")

    return {"message": "Department deleted successfully"}


@router.get("/", response_model=list[DepartmentResponse])
def list_departments_endpoint(db: Session = Depends(get_db)):
    return get_all_departments(db)


@router.get("/{department_id}", response_model=DepartmentResponse)
def get_department_endpoint(department_id: int, db: Session = Depends(get_db)):
    department = get_department(db, department_id)
    if not department:
        raise HTTPException(status_code=404, detail="Department not found")
    return department


@router.put("/{department_id}", response_model=DepartmentResponse)
def update_department_endpoint(
    department_id: int,
    update_data: DepartmentUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    try:
        result = update_existing_department(db, department_id, update_data)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    if not result:
        raise HTTPException(status_code=404, detail="Department not found")

    return result

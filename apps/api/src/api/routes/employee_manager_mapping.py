"""Employee Manager Mapping API endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.dependencies import check_role, get_db
from core.security import get_current_user

from domain.employee_manager_mapping.schema import (
    EmployeeManagerMappingCreate,
    EmployeeManagerMappingResponse,
    EmployeeManagerMappingUpdate,
)

from services.employee_manager_mapping_service import (
    create_new_mapping,
    delete_existing_mapping,
    get_all_mappings,
    get_employee_manager,
    get_mapping,
    update_existing_mapping,
)

router = APIRouter(prefix="/employee-manager-mapping", tags=["Employee Manager Mapping"],)


@router.post("/", response_model=EmployeeManagerMappingResponse)
def create_mapping_endpoint(
    payload: EmployeeManagerMappingCreate,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    return create_new_mapping(db, payload)


@router.get("/", response_model=list[EmployeeManagerMappingResponse])
def list_mappings_endpoint(
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    return get_all_mappings(db)


@router.get("/employee/{employee_id}")
def get_employee_manager_endpoint(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    mapping = get_employee_manager(db, employee_id)
    if not mapping:
        raise HTTPException(
            status_code=404,
            detail="Manager not assigned"
        )
    return mapping


@router.get("/{mapping_id}", response_model=EmployeeManagerMappingResponse)
def get_mapping_endpoint(
    mapping_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    mapping = get_mapping(db, mapping_id)
    if not mapping:
        raise HTTPException(
            status_code=404,
            detail="Mapping not found"
        )
    return mapping


@router.put("/{mapping_id}", response_model=EmployeeManagerMappingResponse)
def update_mapping_endpoint(
    mapping_id: int,
    update_data: EmployeeManagerMappingUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    mapping = update_existing_mapping(db, mapping_id, update_data)
    if not mapping:
        raise HTTPException(
            status_code=404,
            detail="Mapping not found"
        )
    return mapping


@router.delete("/{mapping_id}")
def delete_mapping_endpoint(
    mapping_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    mapping = delete_existing_mapping(db, mapping_id)
    if not mapping:
        raise HTTPException(
            status_code=404,
            detail="Mapping not found"
        )

    return {"message": "Mapping deleted successfully"}

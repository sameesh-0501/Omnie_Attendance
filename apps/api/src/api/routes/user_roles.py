from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.dependencies import check_role, get_db
from domain.user_roles.schema import UserRoleCreate, UserRoleResponse
from services.user_role_service import assign_user_role, get_user_roles, revoke_user_role

router = APIRouter(prefix="/user-roles", tags=["User Roles"])


@router.post("/assign", response_model=UserRoleResponse)
def assign_role(
    payload: UserRoleCreate,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    return assign_user_role(
        db,
        payload.employee_id,
        payload.role_id,
    )


@router.get("/{employee_id}")
def get_roles(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    return get_user_roles(db, employee_id)


@router.delete("/revoke")
def revoke_role(
    employee_id: int,
    role_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    return revoke_user_role(db, employee_id, role_id)

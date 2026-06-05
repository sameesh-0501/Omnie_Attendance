from fastapi import APIRouter, Depends, HTTPException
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
    try:
        return assign_user_role(
            db,
            payload.employee_id,
            payload.role_id,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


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
    try:
        ok = revoke_user_role(db, employee_id, role_id)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    if not ok:
        raise HTTPException(status_code=404, detail="Not found")
    return {"message": "role revoked"}

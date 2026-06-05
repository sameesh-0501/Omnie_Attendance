from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.dependencies import check_role, get_db
from domain.role_permissions.schema import RolePermissionCreate
from services import role_permission_service

router = APIRouter(prefix="/role-permissions", tags=["Role Permissions"])


@router.post("/")
def assign(
    payload: RolePermissionCreate,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    try:
        return role_permission_service.assign_permission(
            db, payload.role_id, payload.permission_id
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.get("/{role_id}")
def get(
    role_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    return role_permission_service.get_role_permissions(db, role_id)


@router.delete("/")
def remove(
    role_id: int,
    permission_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    try:
        ok = role_permission_service.remove_permission(db, role_id, permission_id)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    if not ok:
        raise HTTPException(status_code=404, detail="Not found")
    return {"message": "removed"}

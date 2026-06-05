from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.dependencies import check_role, get_db
from domain.permissions.schema import PermissionCreate, PermissionUpdate, PermissionOut
from services import permission_service

router = APIRouter(prefix="/permissions", tags=["Permissions"])


@router.post("/", response_model=PermissionOut)
def create(
    payload: PermissionCreate,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    try:
        return permission_service.create_permission(db, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=list[PermissionOut])
def list_all(
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    return permission_service.list_permissions(db)


@router.put("/{perm_id}", response_model=PermissionOut)
def update(
    perm_id: int,
    payload: PermissionUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    try:
        permission = permission_service.update_permission(db, perm_id, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not permission:
        raise HTTPException(status_code=404, detail="Not found")

    return permission


@router.delete("/{perm_id}")
def delete(
    perm_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    ok = permission_service.delete_permission(db, perm_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Not found")
    return {"message": "deleted"}

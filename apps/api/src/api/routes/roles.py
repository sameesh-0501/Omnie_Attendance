"""Role API routes."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.dependencies import check_role, get_db
from domain.roles.schema import RoleCreate, RoleUpdate, RoleOut
from services import role_service

router = APIRouter(prefix="/roles", tags=["Roles"])


@router.post("/", response_model=RoleOut)
def create_role(
    payload: RoleCreate,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    try:
        return role_service.create_role(db, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{role_id}", response_model=RoleOut)
def get_role(
    role_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    role = role_service.get_role(db, role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    return role


@router.get("/", response_model=list[RoleOut])
def list_roles(
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    return role_service.list_roles(db)


@router.put("/{role_id}", response_model=RoleOut)
def update_role(
    role_id: int,
    payload: RoleUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    try:
        role = role_service.update_role(db, role_id, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    return role


@router.delete("/{role_id}")
def delete_role(
    role_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(check_role(admin=True, hr=True)),
):
    ok = role_service.delete_role(db, role_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Role not found")
    return {"message": "Role deleted"}

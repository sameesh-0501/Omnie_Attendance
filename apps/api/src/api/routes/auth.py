from typing import Annotated

from fastapi import APIRouter, Depends

from core.security import get_current_user
from domain.auth import CurrentUser

router = APIRouter()


@router.get("/me", response_model=CurrentUser)
def read_current_user(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
) -> CurrentUser:
    return current_user

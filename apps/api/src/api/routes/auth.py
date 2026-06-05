from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi import HTTPException, status

from core.security import get_current_user
from core.config import config
from domain.auth import CurrentUser
from domain.auth import LoginRequest, LoginResponse
from services.auth import AuthService

router = APIRouter(tags=[ "Authentication" ])
settings = config()

if settings.is_microsoft_auth_enabled:
    # Microsoft auth path. Keep this block for future reactivation.
    @router.get("/me", response_model=CurrentUser)
    def read_current_user(
        current_user: Annotated[CurrentUser, Depends(get_current_user)],
    ) -> CurrentUser:
        return current_user
else:
    # Basic username/password auth for local team testing.
    @router.post("/login", response_model=LoginResponse)
    def login(payload: LoginRequest) -> LoginResponse:
        response = AuthService().login(payload)

        if response is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
            )

        return response

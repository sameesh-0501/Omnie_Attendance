from fastapi import APIRouter, HTTPException, status

from domain.auth import LoginRequest, LoginResponse
from services.auth import AuthService

router = APIRouter()


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest) -> LoginResponse:
    response = AuthService().login(payload)

    if response is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    return response

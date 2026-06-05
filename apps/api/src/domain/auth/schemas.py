from pydantic import BaseModel, EmailStr, Field


class CurrentUser(BaseModel):
    id: str
    name: str
    email: str | None = None
    tenant_id: str | None = None
    roles: list[str] = Field(default_factory=list)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


class UserRead(BaseModel):
    id: str
    name: str
    email: EmailStr
    role: str


class LoginResponse(BaseModel):
    user: UserRead
    access_token: str
    token_type: str = Field(default="bearer")

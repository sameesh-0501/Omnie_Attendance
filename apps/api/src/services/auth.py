from secrets import compare_digest

from core.config import config
from core.security import create_basic_access_token
from domain.auth import LoginRequest, LoginResponse, UserRead


class AuthService:
    def login(self, payload: LoginRequest) -> LoginResponse | None:
        settings = config()

        if not compare_digest(payload.email.lower(), settings.admin_email.lower()):
            return None

        if not compare_digest(payload.password, settings.admin_password):
            return None

        user = UserRead(
            id="admin-1",
            name="Attendance Admin",
            email=settings.admin_email,
            role="admin",
        )
        access_token = create_basic_access_token(
            user_id=user.id,
            name=user.name,
            email=user.email,
            role=user.role,
        )

        return LoginResponse(
            user=user,
            access_token=access_token,
        )

from hashlib import pbkdf2_hmac
from hmac import compare_digest

from core.config import config
from core.security import create_basic_access_token
from db.session import SessionLocal
from domain.auth import LoginRequest, LoginResponse, UserRead
from domain.employee.service import get_by_email
from domain.roles.model import Role
from domain.user_roles.model import UserRole


def _verify_password(password: str, password_hash: str) -> bool:
    if password_hash.startswith("pbkdf2_sha256$"):
        try:
            _algo, iterations_text, salt_hex, derived_hex = password_hash.split("$", 3)
            iterations = int(iterations_text)
            salt = bytes.fromhex(salt_hex)
            expected = bytes.fromhex(derived_hex)
        except (ValueError, TypeError):
            return False

        candidate = pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            iterations,
        )
        return compare_digest(candidate, expected)

    return compare_digest(password, password_hash)


def _get_employee_roles(db, employee_id: int) -> list[str]:
    roles = (
        db.query(Role)
        .join(UserRole, UserRole.role_id == Role.id)
        .filter(
            UserRole.employee_id == employee_id,
            Role.is_active == True,  # noqa: E712
        )
        .all()
    )
    role_names = [role.name.lower() for role in roles if role.name.strip()]
    if "employee" not in role_names:
        role_names.append("employee")
    return role_names


class AuthService:
    def login(self, payload: LoginRequest) -> LoginResponse | None:
        settings = config()

        if not compare_digest(payload.email.lower(), settings.admin_email.lower()):
            with SessionLocal() as db:
                employee = get_by_email(db, payload.email)
                if not employee or employee.status.lower() != "active":
                    return None

                if not _verify_password(payload.password, employee.password_hash):
                    return None

                roles = _get_employee_roles(db, employee.id)
                user = UserRead(
                    id=str(employee.id),
                    name=employee.full_name,
                    email=employee.email,
                    role=roles[0],
                )
                access_token = create_basic_access_token(
                    user_id=user.id,
                    name=user.name,
                    email=user.email,
                    role=user.role,
                    roles=roles,
                )

                return LoginResponse(
                    user=user,
                    access_token=access_token,
                )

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
            roles=["admin"],
        )

        return LoginResponse(
            user=user,
            access_token=access_token,
        )
